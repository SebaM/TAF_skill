# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [0.9.1] - 2026-12-20

### Added
- `references/pilot-and-deployment.md`: pilot plan with measurable success criteria (CTAL-TAE 4.1.1), deployment risks and log levels FATAL–TRACE (4.2.1).
- Audit area **A11 Pilot and deployment**; log-level check in A7. The checklist now has 11 areas.
- DESIGN steps for the pilot plan and the deployment risks; TAA decisions D11 (pilot) and D12 (log levels); pilot and risk templates in the blueprint.
- "When not to use" section in `SKILL.md`.
- Assumptions (A-n) and open questions (Q-n, blocking or not) instead of stalling on unanswered questions; new section 8 in the report template.
- Pattern → layer table in `architecture.md`, with the rule that a pattern has to reduce the number of places to edit.

### Changed
- The Files section of `SKILL.md` now says when to read each reference.
- Scanner version set to 0.9.1 (no rule changes).

## [0.9.0] - 2026-12-14

First public pre-release. Feedback welcome, especially false positives and missed findings on real frameworks.

### Added
- `taf-architect` skill with two modes:
  - **AUDIT**: interview, layer mapping, 10-area checklist with maturity scale 0–3, scored report with evidence and CTAL-TAE references.
  - **DESIGN**: TAA decision record, runnable skeletons (Python/pytest, TypeScript/Playwright, Java/JUnit), TAF Definition of Done.
- `layer_check.py` static scanner (Python AST; JS/TS, Java, C# via regex), with rules `LAYER_UPWARD`, `LAYER_SKIP`, `TOOL_IN_TESTS`, `TOOL_CALL_IN_TESTS`, `TOOL_IN_BUSINESS`, `TOOL_CALL_IN_BUSINESS`, `DOMAIN_IN_CORE`, `FIXED_SLEEP`, `HARDCODED_URL`, `HARDCODED_DATE`, `HARDCODED_SECRET`, `BRITTLE_LOCATOR` and `NO_ASSERTION`. Output as Markdown or JSON; `--fail-on` for CI gates.
- Self-test with "good" and "bad" fixtures, `build.sh`, and a GitHub Actions workflow that builds the `.skill` package and attaches it to releases.

### Known limitations
- The scanner is heuristic. JS/TS, Java and C# support has so far been tested only on synthetic examples.
- Layers are auto-detected from folder names. Unusual layouts need `taf-layers.json`.
- Rule names, CLI options and JSON format may still change before 1.0.0.

[0.9.1]: https://github.com/SebaM/TAF_skill/releases/tag/v0.9.1
[0.9.0]: https://github.com/SebaM/TAF_skill/releases/tag/v0.9.0
