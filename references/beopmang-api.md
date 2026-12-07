# 법망 API v4 레퍼런스

> 2026-08 부터 `api.beopmang.org` 는 모든 요청에 HTTP 503 `service_paused` 를 돌려준다 (`retryable: false`, 재개 예상 2027-Q1). 이 문서는 API 가 다시 200 을 돌려줄 때만 쓴다.

## Base URL
```
https://api.beopmang.org/api/v4/{endpoint}?action={action}&{params}
```

## 지원 법령 범위

> 건수는 2026-04-19 기준 법망 API 수치다 (as of 2026-04-19). 이후 갱신하지 않았다.

| 유형 | 수 | API 지원 |
|------|-----|---------|
| 헌법 | 1 | ✅ |
| 법률 | 1,709 | ✅ |
| 대통령령 | 1,975 | ✅ |
| 총리령·부령 | 1,509 | ✅ |
| 국회 등 헌법기관 규칙 | 379 | ✅ |
| 행정규칙 | 23,829 | ✅ |
| 조약 | 3,596 | ✅ |
| **자치법규(조례)** | 18,842 | ⚠️ SKILL.md 자치법규 절 참고 |

---

## 엔드포인트 & 액션

### 1. 법령 검색 — `law?action=search`
| 파라미터 | 설명 |
|---------|------|
| `q` | 법령명 또는 법률 키워드 |
| `mode` | `keyword` (기본값, 항상 사용) |

> ⚠️ `mode=semantic`은 정확도 낮음. 자연어는 반드시 references/keyword-map.md 참고해 법률 키워드로 변환 후 검색.

### 2. 조문 조회 — `law?action=get`
| 파라미터 | 설명 |
|---------|------|
| `law_id` | 법령 ID (**grep 사용 시 필수**) |
| `name` | 법령명 (article 조회 시만 대체 가능) |
| `article` | 조문번호: `3`, `3-2`, `제3조` 모두 허용 |
| `grep` | 조문 텍스트 키워드 검색 — **반드시 `law_id`와 함께 사용** |
| `depth` | `0`=본법만(기본), `1`=시행령 포함, `2`=시행규칙까지 |

> ⚠️ **`grep` + `name` 조합 작동 안 함.** grep 전에 search로 `law_id` 먼저 확보.

> ⚠️ **`from`/`to` 단독 사용 시 overview 반환.** 조문 범위 필요하면 grep 또는 개별 article 호출로 대체.

> ⚠️ **`depth=1` 응답 구조**: 시행령 조문은 `data.enforcement[].articles`에 별도 담김.
```python
본법_조문   = data["articles"]
시행령_조문 = [a for enf in data.get("enforcement", []) for a in enf["articles"]]
```

### 3. 법령 개요 — `tools?action=overview`
법령 전체 구조, 상위 조문, 관련 판례, 계류 의안, 법령 간 인용 관계(xref) 반환.

| 파라미터 | `law_id` 또는 `name` |
|---------|------|

### 4. 판례 검색 — `case?action=search`
| 파라미터 | 설명 |
|---------|------|
| `q` | 법률 키워드 |
| `mode` | `keyword` 권장 (`hybrid` 사용 시 `total` 키 없을 수 있음) |
| `law_id` | 특정 법령 관련 판례만 |
| `article` | 특정 조문 관련 판례만 |

> ⚠️ 응답에 `total` 키 없을 수 있음 → `data.get("results", [])` 로 접근.

### 5. 판례 상세 — `case?action=get`
| 파라미터 | `id` (prec_id) |
|---------|------|

**응답**: `case_no`, `decision_date`, `summary`, `reasoning`, `ref_articles`, `ref_cases`

### 6. 조문 비교 — `tools?action=compare`
| 파라미터 | 설명 |
|---------|------|
| `law_ids` | 비교할 법령 ID (콤마 구분) |
| `articles` | 비교할 조문 (콤마 구분) |

> ⚠️ `regions` 파라미터(자치법규 비교)는 결과 0건이었다. 조례는 SKILL.md 의 자치법규 절을 따른다.

### 7. 개정 이력 — `law?action=history`
| 파라미터 | `q` (법령명 또는 law_id) |
|---------|------|

**응답**: `{law_id, law_name, total, revisions: [{type, new_date, old_date, changed}]}`

### 8. 인용 검증 — `tools?action=verify`
사용자가 말한 법적 주장이 실제 조문과 일치하는지 검증.

| 파라미터 | `q` (검증할 텍스트) |
|---------|------|

**활용**: "전입신고하면 당일부터 대항력" → `exists: false` → 실제 조문으로 교정

---

## 일반 워크플로우

### 기본: 법령명이 명확한 경우
```
1. law?action=search&q={키워드}         → law_id 확보
2. tools?action=overview&law_id={id}    → 구조 파악
3. law?action=get&law_id={id}&article={N}
```

### 키워드 질문: "광고 문자 보내도 돼?"
```
1. keyword-map.md → "광고성 정보", "정보통신망"
2. law?action=search&q=정보통신망
3. law?action=get&law_id={id}&grep=광고성+정보
4. 조문 원문 + 실무 해석
```

### 시행령까지 확인
```
law?action=get&law_id={id}&article={N}&depth=1
→ data.articles (본법) + data.enforcement[].articles (시행령) 분리 파싱
```

### 법적 주장 교정
```
tools?action=verify&q={주장}
→ exists=false → 실제 조문 조회 후 교정
```

---
## 오류 처리

- grep 은 `law_id` 필수. name 으로 대체 불가
- 검색 결과 없으면 references/keyword-map.md 참고해 더 짧은 키워드로 재검색
- `case?action=search` → `data.get("results", [])` 로 안전하게 접근
- `depth=1` → `data.enforcement[].articles` 별도 파싱
