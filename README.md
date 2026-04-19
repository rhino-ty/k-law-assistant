# Korean Law

> Claude Code skill for real-time Korean law lookup using the Beopmang API (법망 API v4).

## What it does

Searches and explains Korean laws, statutes, court cases, and revision history in real time. When you ask a legal question in Korean, this skill:

1. Converts everyday language to legal terminology (via keyword map)
2. Calls the [Beopmang API](https://api.beopmang.org) to fetch actual statute text
3. Returns the relevant articles with practical explanation
4. Cites case law when available
5. Clearly states limitations (not legal advice)

## Coverage

| Type | Count | Supported |
|------|-------|-----------|
| Constitution | 1 | Yes |
| Acts (법률) | 1,709 | Yes |
| Presidential Decrees (대통령령) | 1,975 | Yes |
| Ministerial Ordinances (총리령/부령) | 1,509 | Yes |
| Administrative Rules (행정규칙) | 23,829 | Yes |
| Treaties (조약) | 3,596 | Yes |
| Local Ordinances (자치법규) | 18,842 | Partial (web search fallback) |

## Install

```bash
npx skills add rhino-ty/korean-law
```

## Example questions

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

## API Endpoints

| Endpoint | Action | Use case |
|----------|--------|----------|
| `law` | `search` | Search laws by keyword |
| `law` | `get` | Get specific articles |
| `law` | `history` | Revision history |
| `case` | `search` | Search court cases |
| `case` | `get` | Case details |
| `tools` | `overview` | Law structure & cross-references |
| `tools` | `compare` | Compare articles across laws |
| `tools` | `verify` | Verify legal claims against actual text |

## File structure

```
SKILL.md                        # Main skill instructions + API reference
references/
  keyword-map.md                # Everyday Korean → legal keyword mapping
```

## Limitations

| Area | Why | Alternative |
|------|-----|-------------|
| Traffic accident fault ratios | Insurance industry standards | Korea Insurance Development Institute |
| Tax calculations | Too many individual variables | Consult a tax accountant |
| Administrative interpretations | Requires official channels | Ministry of Government Legislation portal |

> All responses include: "This is not legal advice. Consult a lawyer for your specific situation."

## Language

- Optimized for **Korean** questions
- Skill instructions: Korean
- API responses: Korean

## License

MIT
