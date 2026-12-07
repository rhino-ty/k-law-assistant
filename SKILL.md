---
name: k-law-assistant
description: >
  Korean law lookup skill. Primary backend is Beopmang API v4 (api.beopmang.org),
  which is paused (HTTP 503 service_paused since at least 2026-08, recovery expected 2027-Q1);
  while it is down, falls back to the official law.go.kr DRF OpenAPI (needs a free OC id
  with a registered IP) and then to web search.
  Searches statutes, articles, court cases, and revision history.
  Converts everyday Korean to legal keywords via keyword-map and verifies legal claims.
  Triggers on Korean law names (민법, 근로기준법, 형법, etc.),
  legal questions (합법이야, 해도 돼, 처벌, 권리), and statute citations.
license: MIT
metadata:
  author: rhino-ty
  version: "1.2.0"
---

# Korean Law Skill

**법망 API v4**를 활용해 대한민국 현행 법령을 실시간 조회하는 스킬.

## ⚠️ 서비스 상태 (2026-12-07 확인)

**법망 API v4 는 운영 중단 상태다.** 모든 요청이 HTTP 503 을 돌려준다 (2026-08-06 처음 확인, 2026-12-07 재확인).

```json
{
  "ok": false,
  "error": "service_paused",
  "service_status": "paused",
  "service_notice": {
    "title": "서비스 운영 일시 중단 안내",
    "retryable": false,
    "estimated_recovery": "2027-Q1"
  }
}
```

공지 사유는 서버의 물리적 장애이고, 재개는 2027년 초로 예상한다. 중단 기간에는 references/beopmang-api.md 의 워크플로우가 전부 실패한다.

### 조회 순서

1. **법망 API** — 요청 하나로 응답하는지 먼저 본다. 200 이면 아래 정상 워크플로우로 진행.
   503 `service_paused` 면 재시도하지 않는다 (`retryable: false`). 2로 간다.
2. **국가법령정보센터 DRF OpenAPI** — 사용자가 OC 를 설정해 둔 경우만. 아래 「DRF 폴백」 참고.
3. **웹검색** — OC 가 없거나 DRF 도 실패하면. 출처를 밝히고 국가법령정보센터(law.go.kr)에서 원문을 확인하라고 안내한다.

### DRF 폴백 (국가법령정보센터 OpenAPI)

**사전 준비 (사용자가 직접 해야 한다)**

- open.law.go.kr 에서 OPEN API 활용 신청 → OC 발급 (무료. 신청한 이메일의 `@` 앞부분)
- 호출하는 PC·서버의 IP 주소(또는 도메인) 등록
- `OC=test` 는 2026-11 부터 막혔다. 호출하면 다음 응답이 온다:
  `사용자 정보 검증에 실패하였습니다.` / `OPEN API 호출 시 사용자 검증을 위하여 정확한 서버장비의 IP주소 및 도메인주소를 등록해 주세요.`

**조회**

```bash
# 1) find the law serial number (MST)
curl -sSG "https://www.law.go.kr/DRF/lawSearch.do" \
  --data-urlencode "OC=<your OC id>" --data-urlencode "target=law" \
  --data-urlencode "type=XML" --data-urlencode "query=정보통신망법"
# 2) fetch one article: JO = article 4 digits + branch 2 digits (제32조=003200, 제45조의3=004503)
curl -sSL "https://www.law.go.kr/DRF/lawService.do?OC=<your OC id>&target=law&MST=<MST>&type=XML&JO=004503"
```

**주의**

- 한글 `query` 를 손으로 percent-encode 하지 않는다. 글자가 깨진다 (`정보통신망` → `정보통시망` 으로 들어가 0건). 항상 `--data-urlencode` 로 넘긴다.
- law.go.kr 웹 페이지(`https://www.law.go.kr/법령/...`, 검색 화면)는 JS 렌더링이라 WebFetch·curl 로는 본문이 오지 않는다. DRF 만 쓴다.
- 응답 XML 은 `조문단위 > 조문내용`, `항 > 항내용`, `호 > 호내용` 으로 중첩된다. Python `xml.etree.ElementTree` 로 파싱한다.
- 판례·개정 이력·인용 검증(`verify`)은 이 폴백에서 다루지 않는다. 웹검색으로 대신하고 한계를 밝힌다.
- 출처 표기: `국가법령정보센터 DRF (조회일 YYYY-MM-DD) 기준`.

## 법망 API (중단 중)

엔드포인트·파라미터·워크플로우는 [references/beopmang-api.md](references/beopmang-api.md). 「조회 순서」 1 에서 200 이 올 때만 읽는다.

## ⚠️ 자치법규(조례) 처리 워크플로우

조례 질문이 오면 다음 순서로 처리한다.

### Step 1 — API 지원 여부 먼저 확인
```
law?action=search&q={지역명}+{조례명 키워드}
```
- 결과에 `law_type`이 `조례` 또는 `자치법규`인 항목이 있으면 → **API 지원 시작된 것. 정상 워크플로우로 진행.**
- 결과가 0건이거나 법률/대통령령만 나오면 → Step 2로 이동.

### Step 2 — 웹검색으로 대체
API 미지원 확인 시 web_search 도구로 직접 조회:
```
검색 쿼리 예시:
"서울시 전동킥보드 조례 내용"
"[지역명] [주제] 조례 제N조"
"자치법규 정보시스템 [조례명]"
```

### Step 3 — 결과 안내
응답에 반드시 출처 명시:
- API로 찾은 경우: `법망 API (source_timestamp 날짜) 기준`
- 웹검색으로 찾은 경우: `[출처 사이트] 기준 — 자치법규 정보시스템(elis.go.kr)에서 최신본 확인 권장`
- 둘 다 못 찾은 경우: `자치법규 정보시스템(elis.go.kr)에서 직접 검색하세요.` 안내

---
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
8. 데이터 출처: 법망 API 는 `meta.source_timestamp` 날짜, DRF·웹검색은 조회일과 출처 표기

## 오류 처리

- 법망 API 가 503 `service_paused` → 재시도하지 말고 「조회 순서」의 DRF → 웹검색으로
- 법망 API 자체 오류 처리는 references/beopmang-api.md
