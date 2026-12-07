---
name: k-law-assistant
description: >
  Korean law lookup. Fetches the current text of Korean statutes, enforcement decrees and rules
  (법률·시행령·시행규칙) by name and article number from 국가법령정보센터 (law.go.kr) with a
  bundled script that needs no API key, finds articles by keyword, reads court precedents by
  case number, and maps everyday Korean to legal terms via keyword-map. Use it whenever an answer
  depends on what a Korean statute currently says, since statutes are amended often.
  Triggers on Korean law names (민법, 근로기준법, 형법, 정보통신망법, etc.), statute citations
  (제50조, 제3조의2), and legal questions (합법이야, 해도 돼, 처벌, 권리).
license: MIT
metadata:
  author: rhino-ty
  version: "1.3.0"
---

# Korean Law Skill

대한민국 현행 법령 원문을 조회해 그 문장에 근거해 답한다. 법령은 자주 개정되고 기억하는 조문은 낡았을 수 있다(예: 정보통신망법 제50조의3 은 2026-03-31 에 신설됐다). 그래서 조문을 인용하기 전에 원문을 조회한다.

## 조회 경로 (2026-12-07 확인)

| 필요한 것 | 경로 |
|------|------|
| 법률·시행령·시행규칙 조문 | `scripts/law.py` (키 불필요, 아래) |
| 판례 원문 (사건번호를 알 때) | WebFetch `https://www.law.go.kr/판례/(2016다271226)` |
| 판례 찾기, 행정규칙·고시, 법령해석례 | 웹검색. 찾은 사건번호·조문은 위 두 경로로 원문을 확인한다 |
| 자치법규(조례) | 아래 「자치법규」 |
| law.py 가 exit 2 이고 사용자가 OC 를 알려 준 경우 | 아래 「DRF」 |

법망 API (`api.beopmang.org`)는 2026-08 부터 모든 요청에 HTTP 503 `service_paused` (`retryable: false`, 재개 예상 2027-Q1)라 경로에서 뺐다. 2027 년 이후이거나 사용자가 요청할 때만 한 번 호출해 보고, 200 이면 references/beopmang-api.md 의 판례 검색·개정 이력·주장 검증(`verify`)을 쓴다.

### scripts/law.py

이 스킬 폴더 안의 스크립트다. Python 3.9+ 표준 라이브러리만 쓴다.

```bash
python3 -I <스킬 폴더>/scripts/law.py 정보통신망법 50 50의3   # 조문 전문
python3 -I <스킬 폴더>/scripts/law.py 근로기준법 --grep 가산    # 키워드가 든 조문 (번호를 모를 때)
python3 -I <스킬 폴더>/scripts/law.py "근로기준법 시행령"       # 조문 제목 목차
```

- 출력 첫 줄 = 정식 법령명 | 시행일 | 공포일 | law.go.kr URL | 조회일. 답변의 출처 표기에 이 줄을 쓴다.
- law.go.kr 은 공포된 최신 판을 보여 주므로 아직 시행 전인 판일 수 있다(2026-12-07 도로교통법 = 2027-06-03 시행분). 그러면 둘째 줄이 `!` 경고다. 그 판의 개정 문장을 현행처럼 인용하지 않는다.
- 법령명은 정식 명칭이나 흔한 약칭(정보통신망법, 성폭력처벌법)을 받는다. exit 1 이면 정식 명칭으로 다시 시도한다.
- `--grep` 은 글자 그대로 찾는다. 일상어가 아니라 조문에 실제로 쓰이는 어간을 넣는다(근로기준법에서 「가산임금」은 제56조를 놓치고 「가산」은 잡는다. 제56조 원문은 「가산하여」).
- 본문이 「대통령령으로 정한다」로 넘기고 답이 그 기준(기간·금액·매체)에 달려 있으면 시행령도 조회한다.
- 공식 API 가 아니라 law.go.kr 웹 뷰어(`/법령/{이름}` → `LSW/lsInfoR.do`)를 읽는다. exit 2 면 화면 구조가 바뀐 것이니 DRF 나 웹검색으로 넘어가고 그 사실을 답에 밝힌다.
- `https://www.law.go.kr/법령/...` 페이지를 WebFetch 하면 조문이 없다(본문을 JS 로 불러온다). 판례 페이지는 서버가 본문을 그려서 WebFetch 로 읽힌다.

### DRF (국가법령정보센터 OpenAPI)

사용자가 open.law.go.kr 에서 OC(신청한 이메일의 `@` 앞부분)를 발급받고 호출할 PC·서버의 IP 를 등록해 둔 경우만 쓴다. `OC=test` 는 2026-11 부터 「사용자 정보 검증에 실패하였습니다」로 막혔다.

```bash
# 1) find the law serial number (MST)
curl -sSG "https://www.law.go.kr/DRF/lawSearch.do" \
  --data-urlencode "OC=<your OC id>" --data-urlencode "target=law" \
  --data-urlencode "type=XML" --data-urlencode "query=정보통신망법"
# 2) fetch one article: JO = article 4 digits + branch 2 digits (제32조=003200, 제45조의3=004503)
curl -sSL "https://www.law.go.kr/DRF/lawService.do?OC=<your OC id>&target=law&MST=<MST>&type=XML&JO=004503"
```

- 한글 `query` 를 손으로 percent-encode 하면 글자가 깨진다 (`정보통신망` → `정보통시망` 으로 들어가 0건). 항상 `--data-urlencode` 로 넘긴다.
- 응답 XML 은 `조문단위 > 조문내용`, `항 > 항내용`, `호 > 호내용` 으로 중첩된다. Python `xml.etree.ElementTree` 로 파싱한다.

## 자치법규

law.py 는 조례·규칙을 찾지 못한다. 웹검색으로 찾고(예: 「서울특별시 개인형 이동장치 조례 제N조」), 출처 사이트를 밝힌 뒤 자치법규정보시스템(elis.go.kr)에서 최신본을 확인하라고 안내한다. 못 찾으면 elis.go.kr 에서 직접 검색하도록 안내한다.

## 이 스킬이 직접 답하기 어려운 영역

| 영역 | 이유 | 대안 |
|------|------|------|
| 교통사고 **과실비율** | 보험약관·손해보험협회 기준 | 손해보험협회 과실비율 인정기준 안내 |
| 세금 **실제 계산** | 개별 사안 변수 많음 | 조문 안내 후 세무사 상담 권장 |
| **행정해석·유권해석** | 법제처 질의회신 채널 | 법제처 법령해석 포털 안내 |
| 판례 경향 통계 | 개별 조회만 가능 | 개별 판례 요지 제공 |

---

## 응답 작성 규칙

1. 일상어 → references/keyword-map.md 참고, 법률 키워드 변환 후 검색
2. 조문 원문 인용 + 핵심 강조
3. 법령명 + 조문번호 항상 명시: `정보통신망법 제50조 제1항`
4. 실무 의미 함께 설명
5. 관련 판례 있으면 사건번호 + 요지 제시
6. 커버 안 되는 영역은 한계 명시 + 대안 안내
7. 마지막에: "이는 법적 자문이 아니며, 구체적 사안은 변호사 상담 권장"
8. 데이터 출처: law.py 출력 첫 줄(시행일·조회일), 웹검색은 출처 사이트와 조회일 표기

