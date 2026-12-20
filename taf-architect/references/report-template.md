# Audit report template

```markdown
# TAF audit — <project name>
Date: <YYYY-MM-DD> · Scope: <repo/path, commit> · Mode: AUDIT · Context: <PoC | pilot | long-lived>

## 1. Summary
Verdict: **Healthy | Needs work | At risk** — one sentence why.
Top 3 findings (one line each), top 3 strengths.

## 2. Context (from interview)
SUT and interfaces · goal and lifetime · authors · stack · main pain point.
Assumptions made: see section 8.

## 3. Structure map
| Path | Layer | Notes |
|---|---|---|
| tests/ | Test Scripts | |
| pages/, flows/ | Business Logic | |
| framework/ | Core Libraries | |
| conftest.py | Composition root | |

Dependency diagram (mermaid) showing actual vs. expected direction; mark violations in red.

## 4. Scorecard
| Area | Score 0–3 | Key evidence |
|---|---|---|
| A1 Context fit | | |
| A2 Architecture & layers | | |
| … | | |
| A10 Continuous improvement | | |
| A11 Pilot & deployment | | |

## 5. Findings (most severe first)
### F1 — <title>  ·  Severity: High  ·  Level: TAF  ·  Ref: CTAL-TAE 3.1.3
**Observation:** …
**Evidence:** `tests/test_login.py:42` — `page.locator("#submit").click()`
**Impact:** …
**Recommendation:** Move to `LoginPage.submit()` in Business layer; test calls `login_flow.login(user)`.
*(Label any point that is practice beyond the syllabus.)*

## 6. Improvement plan
- **Quick wins (≤1 day):** …
- **Next iteration:** …
- **Strategic:** …

## 7. Scanner notes
Scanner version/config, raw counts, false positives dropped (n) and why.

## 8. Assumptions & open questions
- **A-1**: <assumption>. Impact: <...>
- **Q-1** (confirms A-1): <question>. Blocking: yes / no
```

Keep the report proportional: a small repo gets a 1–2 page report. Don't pad with passed checks; list them compactly.
