# Interview guide

Ask in batches of 3–5, most decisive first. Skip anything you can read from the repo and confirm it instead
("I see pytest + Playwright and a GitHub Actions workflow — correct?"). Record unanswered items as assumptions.

## Batch 1 — Context (always)

| # | Question | Why it matters |
|---|---|---|
| 1 | What is the SUT and through which interfaces can it be driven? (web UI, REST/GraphQL, mobile, desktop, messaging, DB, embedded) | Decides adapters in Core and where tests should touch the SUT (gTAA test adaptation). |
| 2 | Goal and expected lifetime of the automation: PoC, pilot, or long-lived regression asset? How many SUTs / teams will share it? | Decides number of layers and how generic Core must be. |
| 3 | Who writes and who reads the tests? (developers, TAEs, manual testers, business analysts) | Decides approach: structured / data-driven / keyword-driven / BDD. |
| 4 | What hurts today? (flaky tests, maintenance after UI changes, slow runs, unclear failures, low trust, no CI) | Focuses the audit; becomes the top of the report. |

## Batch 2 — Stack and environment

| # | Question | Why it matters |
|---|---|---|
| 5 | Language, test runner, automation tools, and any tools mandated by the organisation? | Blueprint choice; tool lock-in risk. |
| 6 | Where do tests run: local, CI (which?), containers, cloud grids? Which test environments exist and who owns them? | Pipeline integration, environment risks. |
| 7 | How is test data created and cleaned up? (shared DB, API setup, fixtures, production copies) | Test independence, data aging, privacy. |
| 8 | Are there testability hooks in the SUT? (stable IDs like `data-testid`, test APIs, feature flags, logs, health endpoints) | Locator strategy, observability, setup via API. |

## Batch 3 — Practices (AUDIT mainly)

| # | Question | Why it matters |
|---|---|---|
| 9 | How are tests versioned relative to the SUT? Same repo, separate repo, tags/branches aligned? | Configuration management of testware. |
| 10 | Which suites run when? (smoke on every commit, regression nightly, …) Do any act as quality gates? | CI/CD integration and feedback time. |
| 11 | What do you get after a failed run? (logs with test ID, screenshots, SUT logs, trend history) Who reads the report? | Logging and reporting maturity. |
| 12 | Is the framework code itself tested or reviewed? Static analysis, coding standards, code review? | Verification of the TAS, maintainability. |
| 13 | How do you handle flaky tests today? (retries, quarantine, root cause) | Reliability; hidden failures. |

## Batch 4 — Constraints (ask only if relevant)

- Regulated domain / audit trail needs? Safety-critical?
- Performance or security testing in scope of the same TAF?
- Budget/licensing limits, open-source only?
- Timeline for first useful results?
- Is a pilot planned, or was one done? What did it have to prove? (pilot plan, A11)
- Infrastructure limits: firewalls or proxies, real devices, agents that update themselves? (deployment risks, A11)

## What each answer changes — quick map

| Answer | Consequence |
|---|---|
| PoC, few tests, short life | Minimal structure, maybe scripts only. Don't recommend 3 layers yet; say when to introduce them. |
| Long-lived, several SUTs/teams | Three layers; Core as a separate shared package with its own versioning and tests. |
| Business users write tests | Keyword-driven or BDD on top of Business layer; TAEs own keywords/steps. |
| Developers write tests | Structured scripting / TDD-style, code-first, in the SUT repo. |
| Many data variants of the same flow | Data-driven layer (external data files) on top of Business. |
| UI changes often | Page objects + stable locators + flow model; push setup/checks to API. |
| No testability hooks | Report as a SUT design-for-testability finding; propose `data-testid`, test APIs. |
| No CI | Start with one smoke job as a quality gate before scaling the suite. |
| Long-lived TAS, no pilot planned | Propose a short pilot with success criteria before scaling the suite (D11). |

## Assumptions and open questions

Never stall on a missing answer. Record it and continue.

- **A-n**: the assumption and its impact. Example: `A-1: tests run on GitHub Actions (workflow file found). Impact: the CI job in the skeleton targets GitHub Actions.`
- **Q-n**: only when the answer could change a layer boundary, the scripting approach, a tool-dependent decision or pipeline placement. Example: `Q-1 (confirms A-3): Will business analysts write scenarios? Blocking: yes, it decides between BDD and structured scripting.`

Put blocking Q-n first in the next batch. If nobody answers, deliver on the assumptions and list the open questions at the end of the output.
