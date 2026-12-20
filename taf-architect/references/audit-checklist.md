# Audit checklist

For each check record: **Pass / Partial / Fail / Not verifiable**, evidence (`path:line`, config, interview answer), and
the CTAL-TAE reference. `[S]` = scanner (`scripts/layer_check.py`) produces candidate evidence; always confirm manually.

## Maturity scale (per area)

| Score | Meaning |
|---|---|
| 0 — Absent | Practice not present, or contradicted by the code. |
| 1 — Ad hoc | Present in places, inconsistent, depends on individuals. |
| 2 — Defined | Applied consistently, visible in structure/conventions; a few gaps. |
| 3 — Managed | Consistent, enforced (lint rules, review, CI checks) and measured. |

Overall verdict: **Healthy** (no area < 2, A2 ≥ 2), **Needs work** (any area at 1 or A2 = 1), **At risk** (A2 = 0, or two+ areas at 0).
Adjust for context: a PoC is judged against PoC expectations — say so explicitly.

---

## A1. Context fit and test basis (ch. 1–2)
- [ ] Automation goals stated and measurable (what should improve, for whom).
- [ ] Scope matches what is worth automating (stable, repeated, high-risk; not one-off checks).
- [ ] SUT analysed: interfaces, testability hooks, third-party dependencies, environments.
- [ ] Tool choice justified against requirements (not just "team knew it").
- [ ] Test level / pyramid distribution sensible (not all through the UI).

## A2. Architecture and layers (3.1.1, 3.1.3) — highest weight
- [ ] Layers identifiable in folder/package structure (Tests / Business / Core, or a justified alternative). `[S]`
- [ ] Number of layers fits lifetime and scale (not over- or under-engineered).
- [ ] Dependencies point downward only; no Core → Business/Tests imports. `[S]`
- [ ] Test scripts contain no locators, driver/HTTP calls or tool APIs. `[S]`
- [ ] Business layer uses Core for SUT access, not the tool API directly. `[S]`
- [ ] Core contains no domain names, business rules or product-specific values. `[S]` (with `--domain-terms`)
- [ ] Composition root (fixtures/hooks/DI) wires layers; contains no test logic.
- [ ] Interfaces between layers are stable; a Core change doesn't ripple into tests.
- [ ] Core is reusable for another SUT (could be extracted as a package).
- [ ] One-place-per-change: a locator or business rule change touches one place.
- [ ] Naming conventions per layer are clear and documented.

## A3. Scripting approach (3.1.4)
- [ ] Approach(es) identified and fit the authors (developers vs. analysts vs. business).
- [ ] No leftover capture/playback or linear scripts in the maintained suite.
- [ ] Data-driven: data external, readable, versioned; one script per flow.
- [ ] Keyword-driven: keywords at business level, documented, governed, no duplicates.
- [ ] BDD: steps reusable, map to Business layer, scenarios declarative (not click-by-click).

## A4. Design principles and patterns (3.1.5)
- [ ] Page objects / screen objects encapsulate locators and expose operations.
- [ ] Flow model or facade used for multi-step business flows instead of long tests.
- [ ] SOLID visible: small focused classes; new reporter/adapter can be added without editing existing ones; dependencies injected.
- [ ] No god-classes / "utils" dumping grounds mixing layers.
- [ ] Duplication controlled (DRY) without obscuring test intent.

## A5. Code quality and robustness (4.3.1, 8.1.x)
- [ ] Condition-based waits; no fixed sleeps. `[S]`
- [ ] Stable locators (test IDs, roles), no absolute XPath / index-based selectors. `[S]`
- [ ] No hard-coded URLs, credentials, dates, environment values. `[S]`
- [ ] Every test asserts something meaningful (missing assertion = false confidence). `[S]`
- [ ] Tests independent: own setup/teardown, any order, parallel-safe.
- [ ] Setup and cleanup via API/DB where possible, UI only for what is under test.
- [ ] Coding standards + static analysis + code review applied to testware.
- [ ] Error handling: failures are explicit, not swallowed by try/except or broad retries.

## A6. Test data (2.x, 8.1.x)
- [ ] Test data strategy defined (generated, seeded, API-created) and documented.
- [ ] No dependency on fixed calendar dates or pre-existing shared records (data aging).
- [ ] Sensitive data not used or properly masked/synthetic.
- [ ] Data cleanup automatic.

## A7. Logging and reporting (4.2.x, 6.1.1, 6.1.3)
- [ ] Log levels agreed (FATAL, ERROR, WARN, INFO, DEBUG, TRACE; see `pilot-and-deployment.md`) and used consistently; each log line linked to a test ID.
- [ ] On failure: screenshot / request-response / SUT log excerpt captured automatically.
- [ ] TAS logs and SUT logs can be correlated (timestamps, correlation IDs).
- [ ] Machine-readable results (JUnit XML or equivalent) produced.
- [ ] Reports tailored to audiences (developers, testers, management); trends/history available.
- [ ] Failure analysis process: distinguishes SUT defect / test defect / environment / data.

## A8. CI/CD and configuration management (5.1.1–5.1.3)
- [ ] Suites run in the pipeline; smoke/fast tests as a quality gate on commit or merge.
- [ ] Split by stage/level (unit, API, contract, UI, regression) with sensible timing.
- [ ] Testware versioned and aligned with SUT versions (same repo or tagged compatibility).
- [ ] Environment configuration externalised; environments reproducible (containers / IaC).
- [ ] Contract tests considered where services integrate (consumer/provider).
- [ ] Pipeline results visible and acted upon (not ignored red builds).

## A9. Verification of the TAS (7.1.1, 7.1.2)
- [ ] TAF components have their own tests (config, adapters, utilities) — runnable without the SUT.
- [ ] Test environment and tool setup verified (versions, connectivity, intrusiveness understood).
- [ ] Automated scripts verified: known-pass and known-fail checks, no silent passes.
- [ ] Flaky tests detected, tracked and fixed by root cause (not just retried).

## A10. Continuous improvement (8.1.1–8.1.3)
- [ ] Metrics tracked (execution time, flakiness rate, failure causes, maintenance effort).
- [ ] Regular review of testware; consolidation and refactoring after SUT changes.
- [ ] Execution time fits its window (parallelism, prioritisation, test selection).
- [ ] Improvement backlog exists and is prioritised.

## A11. Pilot and deployment (4.1.1, 4.2.1)
- [ ] A pilot (or the PoC) had written questions and measurable success criteria, and ended with a recorded decision.
- [ ] More than one option or prototype was compared where the choice was open (tool, language, approach).
- [ ] The TAS entered the pipeline early, not bolted on at the end.
- [ ] Firewall openings, ports and routes the TAS needs are known and documented.
- [ ] Agent and test machine resources fit the parallel load; capacity was measured, not guessed.
- [ ] Network and device problems are distinguishable from test failures (health checks, clear log messages).
- [ ] Real devices, if used, are checked before a run (power, battery, network, SUT reachable).
- [ ] Testware is packaged and versioned; shared parts are published with their own version.
- [ ] Harness, agent and device updates are controlled (pinned versions, planned upgrades), not automatic surprises.

For a TAS that grew without a pilot, mark the pilot checks "not verifiable", judge the area on the deployment checks, and say so in the report.

---

## Severity for findings

| Severity | Use when |
|---|---|
| **Critical** | Results cannot be trusted (missing assertions, swallowed failures, tests depending on each other) or layering absent in a long-lived TAS. |
| **High** | High maintenance cost or flakiness source (tool calls in tests, sleeps, brittle locators, Core depends on Business). |
| **Medium** | Inconsistency or missing practice with moderate impact (logging gaps, no data strategy, no quality gate). |
| **Low** | Naming, documentation, minor duplication. |
