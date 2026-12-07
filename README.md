# K-Law Assistant

> AI coding agent skill for real-time Korean law lookup using the Beopmang API (법망 API v4).

> [!WARNING]
> **법망 API 운영 중단 (2026-12-07 확인)**
> `api.beopmang.org` 가 모든 요청에 HTTP 503 `service_paused` 를 돌려준다 (`retryable: false`, `estimated_recovery: "2027-Q1"`). 공지 사유는 서버의 물리적 장애다.
> 중단 기간에 이 스킬은 **국가법령정보센터 DRF OpenAPI → 웹검색** 순서로 대신 조회한다. DRF 를 쓰려면 OC 발급과 IP 등록이 필요하다 (아래 [Prerequisites](#prerequisites)). OC 가 없으면 웹검색만 쓴다.

## 이 스킬이 하는 일

한국 법령을 실시간으로 검색하고 설명합니다. 법률 질문을 하면:

1. 일상어를 법률 키워드로 변환 (keyword-map 활용)
2. [법망 API](https://api.beopmang.org)로 실제 조문 원문 조회
3. 관련 조문 + 실무적 해석 제공
4. 판례가 있으면 사건번호 + 요지 제시
5. 법망 API에서 못 찾거나 API가 중단되면 국가법령정보센터 DRF OpenAPI(OC 설정 시) → 웹검색으로 조회
6. 한계 영역은 명확히 고지 (법적 자문 아님)

## 지원 범위

> 건수는 2026-04-19 기준 법망 API 수치다 (as of 2026-04-19). 이후 갱신하지 않았다.

| 유형 | 수 | 지원 |
|------|-----|------|
| 헌법 | 1 | Yes |
| 법률 | 1,709 | Yes |
| 대통령령 | 1,975 | Yes |
| 총리령·부령 | 1,509 | Yes |
| 행정규칙 | 23,829 | Yes |
| 조약 | 3,596 | Yes |
| 자치법규(조례) | 18,842 | API 시도 → 웹검색 fallback |

> **자치법규는 왜 부분 지원인가요?**
> 자치법규(조례)는 각 지방자치단체가 개별 관리하기 때문에 법망 API에 전부 포함되어 있지 않습니다.
> 이 스킬은 먼저 법망 API로 검색을 시도하고, 결과가 없으면 자동으로 웹검색(자치법규 정보시스템 등)으로 전환하여 최신 조례를 찾습니다.

## Prerequisites

- **법망 API**: API key 불필요 (무료 공개). 단, 2026-12 현재 운영 중단 상태다 (2027-Q1 재개 예상)
- **DRF 폴백 (선택)**: 국가법령정보센터 OpenAPI 는 무료지만 **OC 발급과 IP 등록이 필요하다**
  1. [open.law.go.kr](https://open.law.go.kr) 에서 OPEN API 활용 신청 → OC 발급 (신청한 이메일의 `@` 앞부분)
  2. 호출할 PC·서버의 IP 주소(또는 도메인) 등록
  3. 스킬에 OC 를 알려 준다 (예: 대화에서 「내 OC 는 ○○」)
  - `OC=test` 는 2026-11 부터 「사용자 정보 검증에 실패하였습니다 … IP주소 및 도메인주소를 등록해 주세요」 로 막혔다
- 둘 다 없으면 웹검색으로만 답한다 (출처와 원문 확인 안내 포함)

DRF 직접 호출 예시:

```bash
# 1) find the law serial number (MST)
curl -sSG "https://www.law.go.kr/DRF/lawSearch.do" \
  --data-urlencode "OC=<your OC id>" --data-urlencode "target=law" \
  --data-urlencode "type=XML" --data-urlencode "query=정보통신망법"
# 2) fetch one article: JO = article 4 digits + branch 2 digits (제32조=003200, 제45조의3=004503)
curl -sSL "https://www.law.go.kr/DRF/lawService.do?OC=<your OC id>&target=law&MST=<MST>&type=XML&JO=004503"
```

- 한글 `query` 는 손으로 percent-encode 하지 말고 항상 `--data-urlencode` 로 넘긴다 (손 인코딩 시 `정보통신망` → `정보통시망` 으로 깨져 0건)
- law.go.kr 웹 페이지는 JS 렌더링이라 WebFetch·curl 로 본문이 오지 않는다. DRF 만 쓴다
- 응답 XML 은 `조문단위 > 조문내용` / `항 > 항내용` / `호 > 호내용` 으로 중첩된다

## Install

```bash
npx skills add rhino-ty/k-law-assistant -g   # all projects (~/.claude/skills)
npx skills add rhino-ty/k-law-assistant      # this project only (.claude/skills)
```

Or as a Claude Code plugin, from the [rhino-ty/skills](https://github.com/rhino-ty/skills) marketplace:

```
/plugin marketplace add rhino-ty/skills
/plugin install k-law-assistant@rhino-ty
```

## 사용 예시

```
"전세 보증금 못 받으면 어떻게 해?"
→ 주택임대차보호법 제3조의3 (임차권등기명령) 안내

"광고 문자 보내도 돼?"
→ 정보통신망법 제50조 (영리목적 광고성 정보 전송 제한) 조회

"야근 수당 계산은?"
→ 근로기준법 연장근로/가산임금 조문 조회

"이혼 위자료 기준이 뭐야?"
→ 민법 제840조 + 관련 판례 검색
```

## API 엔드포인트

| Endpoint | Action | 용도 |
|----------|--------|------|
| `law` | `search` | 법령 키워드 검색 |
| `law` | `get` | 특정 조문 조회 |
| `law` | `history` | 개정 이력 |
| `case` | `search` | 판례 검색 |
| `case` | `get` | 판례 상세 |
| `tools` | `overview` | 법령 구조 + 상호 인용 관계 |
| `tools` | `compare` | 조문 비교 |
| `tools` | `verify` | 법적 주장 검증 (조문 일치 여부) |

## 파일 구조

```
SKILL.md                        # 메인 스킬 지침
references/
  beopmang-api.md               # 법망 API v4 레퍼런스 (API 재개 시에만 사용)
  keyword-map.md                # 일상어 → 법률 키워드 변환 맵
```

## 한계 영역

| 영역 | 이유 | 대안 |
|------|------|------|
| 교통사고 과실비율 | 보험약관 기준 | 손해보험협회 과실비율 인정기준 |
| 세금 실제 계산 | 개별 사안 변수 | 세무사 상담 권장 |
| 행정해석·유권해석 | 법제처 질의회신 채널 | 법제처 법령해석 포털 |

> 모든 응답에 포함: "이는 법적 자문이 아니며, 구체적 사안은 변호사 상담 권장"

## Language

- **한국어 질문에 최적화**
- 스킬 본문: 한국어
- API 응답: 한국어

## License

MIT
