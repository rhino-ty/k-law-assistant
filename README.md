# K-Law Assistant

> AI coding agent skill for real-time Korean law lookup: current statute text from 국가법령정보센터 (law.go.kr), no API key.

> [!NOTE]
> **법망 API 운영 중단 (2026-12-07 확인)**
> `api.beopmang.org` 가 모든 요청에 HTTP 503 `service_paused` 를 돌려준다 (`retryable: false`, `estimated_recovery: "2027-Q1"`). 1.3.0 부터 이 스킬은 법망 API 없이 `scripts/law.py` 로 law.go.kr 에서 조문을 가져온다. 법망 API 문서는 [references/beopmang-api.md](references/beopmang-api.md) 에 남겨 두었다.

## 이 스킬이 하는 일

한국 법령을 실시간으로 조회하고 설명합니다. 법률 질문을 하면:

1. 일상어를 법령명·조문 후보로 변환 (keyword-map 활용)
2. `scripts/law.py` 로 law.go.kr 에서 현행 조문 원문 조회 (조문 번호를 모르면 키워드로 찾기)
3. 관련 조문 + 실무적 해석 제공
4. 판례는 웹검색으로 사건번호를 찾고 law.go.kr 판례 페이지에서 원문 확인
5. 아직 시행 전인 개정이 섞인 판이면 경고하고 현행 문구를 따로 확인
6. 한계 영역은 명확히 고지 (법적 자문 아님)

## 지원 범위

| 유형 | 경로 |
|------|------|
| 법률·시행령·시행규칙 (헌법 포함) | `scripts/law.py` |
| 판례 | 사건번호를 알면 law.go.kr 판례 페이지, 찾기는 웹검색 |
| 행정규칙(고시)·자치법규(조례)·법령해석례 | 웹검색 (조례는 자치법규정보시스템 elis.go.kr 확인 안내) |

## Prerequisites

- **Python 3.9+** (표준 라이브러리만 사용). API key 불필요
- `scripts/law.py` 는 공식 API 가 아니라 law.go.kr 웹 뷰어를 읽는다. 화면 구조가 바뀌면 exit 2 로 멈추고, 그때는 DRF 나 웹검색으로 넘어간다
- **DRF (선택)**: 국가법령정보센터 OpenAPI 는 무료지만 **OC 발급과 IP 등록이 필요하다**
  1. [open.law.go.kr](https://open.law.go.kr) 에서 OPEN API 활용 신청 → OC 발급 (신청한 이메일의 `@` 앞부분)
  2. 호출할 PC·서버의 IP 주소(또는 도메인) 등록
  3. 스킬에 OC 를 알려 준다 (예: 대화에서 「내 OC 는 ○○」)
  - `OC=test` 는 2026-11 부터 「사용자 정보 검증에 실패하였습니다 … IP주소 및 도메인주소를 등록해 주세요」 로 막혔다

```bash
python3 scripts/law.py 정보통신망법 50 50의3     # 조문 전문
python3 scripts/law.py 근로기준법 --grep 가산    # 키워드가 든 조문
python3 scripts/law.py "근로기준법 시행령"       # 조문 제목 목차
```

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

## 파일 구조

```
SKILL.md                        # 메인 스킬 지침
scripts/
  law.py                        # law.go.kr 조문 조회 (키 불필요)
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
- 조회 결과: 한국어

## License

MIT
