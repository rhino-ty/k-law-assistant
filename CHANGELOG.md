# Changelog

All notable changes to this skill are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.0] - 2026-12-07

### Added

- `.claude-plugin/plugin.json`, so the skill installs as a Claude Code plugin from the `rhino-ty/skills` marketplace.

- Service status notice in README and SKILL.md: Beopmang API v4 answers every request with HTTP 503 `service_paused` (`retryable: false`, `estimated_recovery: "2027-Q1"`), checked live on 2026-12-07
- Fallback lookup through the official 국가법령정보센터 DRF OpenAPI (`lawSearch.do` for the MST, `lawService.do` with `JO` for one article), with OC id application and IP registration steps
- Lookup order in SKILL.md: Beopmang API only if it answers, then DRF when an OC id is configured, then web search
- DRF gotchas: `OC=test` is blocked since 2026-11, Korean `query` must go through `--data-urlencode`, law.go.kr web pages are JS-rendered, and the response XML nesting

### Changed

- "No API key required" now applies to the Beopmang API only; the DRF fallback needs an OC id
- Statute counts in the coverage tables are marked "as of 2026-04-19"
- README install section lists both `-g` (all projects) and project-scope commands
- LICENSE copyright holder is now "Taeyeon Yoon (rhino-ty)"

## [1.1.0] - 2026-04-20

### Changed

- English frontmatter description for skill search, agent-agnostic README, renamed from `korean-law` to `k-law-assistant`

### Added

- README callout on partial local ordinance (자치법규) support

## [1.0.0] - 2026-04-19

### Added

- Initial release: Korean law lookup through Beopmang API v4 with a keyword map from everyday Korean to legal terms

[1.2.0]: https://github.com/rhino-ty/k-law-assistant/compare/c1b5cff...HEAD
[1.1.0]: https://github.com/rhino-ty/k-law-assistant/compare/8c13be1...c1b5cff
[1.0.0]: https://github.com/rhino-ty/k-law-assistant/commit/8c13be1
