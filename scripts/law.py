#!/usr/bin/env python3
"""Fetch current Korean statute text from law.go.kr without an API key.

Usage:
  python3 law.py <법령명>                   # list article headings
  python3 law.py <법령명> 50 45의3 ...      # print those articles in full
  python3 law.py <법령명> --grep <키워드>   # articles whose text contains the keyword

<법령명> is the official name or a common short name (정보통신망법, 근로기준법 시행령).
Covers 법률·대통령령·부령 only; 행정규칙(고시), 자치법규(조례) are not found here.
Uses law.go.kr's own viewer pages (/법령/{name} -> LSW/lsInfoR.do), not an official
API, so the HTML layout may change; exits 2 with a message when parsing fails.
Stdlib only. Exit codes: 0 ok, 1 law or article not found, 2 fetch/parse failure.
"""
import datetime
import html
import re
import sys
import urllib.parse
import urllib.request

BASE = "https://www.law.go.kr"
UA = {"User-Agent": "Mozilla/5.0 (k-law-assistant)"}


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def hidden(page, name):
    m = re.search(r'id="%s" value="([^"]*)"' % name, page)
    return m.group(1) if m else ""


def text_of(fragment):
    fragment = re.sub(r"<script.*?</script>|<style.*?</style>", "", fragment, flags=re.S)
    fragment = re.sub(r"</p>|<br\s*/?>", "\n", fragment)
    fragment = html.unescape(re.sub(r"<[^>]+>", "", fragment))
    lines = (re.sub(r"\s+", " ", ln).strip() for ln in fragment.split("\n"))
    return "\n".join(ln for ln in lines if ln)


JO_RE = re.compile(r"(?:제)?(\d+)(?:조)?(?:의(\d+))?")


def parse_jo(arg):
    m = JO_RE.fullmatch(arg.replace(" ", ""))
    if not m:
        sys.exit(f"조문 번호를 읽지 못했다: {arg} (예: 50, 45의3, 제45조의3)")
    return int(m.group(1)), int(m.group(2) or 0)


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    sys.stdout.reconfigure(line_buffering=True)  # keep stdout/stderr in order
    name, rest = argv[0], argv[1:]
    # allow an unquoted multi-word name: 근로기준법 시행령 56
    while rest and rest[0] != "--grep" and not JO_RE.fullmatch(rest[0].replace(" ", "")):
        name += " " + rest.pop(0)
    grep = None
    if rest[:1] == ["--grep"]:
        if len(rest) < 2:
            sys.exit("--grep 뒤에 키워드가 필요하다")
        grep, rest = rest[1], []

    law_url = f"{BASE}/" + urllib.parse.quote(f"법령/{name}")
    try:
        page = fetch(law_url)
    except Exception as e:  # network or HTTP error
        print(f"law.go.kr 조회 실패: {e}", file=sys.stderr)
        return 2
    seq, ef_yd = hidden(page, "lsiSeq"), re.search(r"efYd = '(\d{8})'", page)
    if not seq:
        print(f"법령을 찾지 못했다: {name} (정식 명칭으로 다시 시도. 행정규칙·고시·자치법규는 이 스크립트 대상이 아니다)", file=sys.stderr)
        return 1
    ef_yd = ef_yd.group(1) if ef_yd else ""
    body_url = f"{BASE}/LSW/lsInfoR.do?lsiSeq={seq}&ancYnChk=0&efYd={ef_yd}"
    try:
        body = fetch(body_url)
    except Exception as e:
        print(f"본문 조회 실패: {e}", file=sys.stderr)
        return 2

    anchors = list(re.finditer(r'<a name="J(\d+):(\d+)"', body))
    if not anchors:
        print("본문에서 조문을 찾지 못했다 (law.go.kr 화면 구조가 바뀌었을 수 있다)", file=sys.stderr)
        return 2
    articles = {}
    for m in anchors:
        nxt = body.find('<a name="', m.end())
        articles[(int(m.group(1)), int(m.group(2)))] = text_of(body[m.end():nxt if nxt > 0 else None].split(">", 1)[-1])

    def iso(d):
        return f"{d[:4]}-{d[4:6]}-{d[6:]}" if len(d) == 8 else "?"

    today = datetime.date.today()
    anc = hidden(page, "ancYd")
    print(f"# {hidden(page, 'lsNm') or name} | 시행 {iso(ef_yd)} | 공포 {iso(anc)} | 국가법령정보센터 {BASE}/법령/{name.replace(' ', '')} | 조회 {today}")
    # law.go.kr serves the newest promulgated version, which may not be in force yet.
    if ef_yd > today.strftime("%Y%m%d") or "현재시행법령확인" in body:
        print(f"! 아직 시행 전인 판이다 (시행 {iso(ef_yd)}). 공포일 {iso(anc)} 의 <개정·신설> 표시가 붙은 문장은 지금 효력이 없다. "
              "현재 시행 중인 문구는 웹검색이나 DRF 로 확인한다.")

    if grep is not None:
        hits = [(k, t) for k, t in articles.items() if grep in t]
        for k, t in hits:
            line = next(ln for ln in t.split("\n") if grep in ln)
            head = re.match(r"제\d+조(?:의\d+)?(?:\([^)]*\))?", t)
            print(f"\n{head.group(0) if head else t[:40]}\n  {line[:200]}")
        print(f"\n{len(hits)}개 조문에 '{grep}'")
        return 0 if hits else 1
    if not rest:
        for t in articles.values():
            head = re.match(r"제\d+조(?:의\d+)?(?:\([^)]*\)| 삭제)?", t)
            print(head.group(0) if head else t[:40])
        return 0
    code = 0
    for arg in rest:
        key = parse_jo(arg)
        if key in articles:
            print("\n" + articles[key])
        else:
            print(f"\n제{key[0]}조" + (f"의{key[1]}" if key[1] else "") + " 없음", file=sys.stderr)
            code = 1
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
