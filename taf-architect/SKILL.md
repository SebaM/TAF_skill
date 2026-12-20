---
name: taf-architect
description: Audit an existing test automation framework (TAF) or design a new one using a layered architecture (test scripts, business logic, core libraries) and the good practices of ISTQB CTAL-TAE v2.0. Starts with a short interview, checks the layers, which way dependencies point, where business logic lives, approaches, patterns, waits, data, logging, CI/CD, maintainability and deployment risks, then writes a scored report or a framework skeleton with a pilot plan. Use it when someone asks to review, audit, assess, refactor, restructure or set up a test automation framework or suite (Selenium, Playwright, Cypress, pytest, JUnit, TestNG, Robot Framework, SpecFlow and similar), asks whether their tests are "well layered", or asks where page objects, steps, keywords or helpers belong. ISTQB does not need to be mentioned.
---

# TAF Architect: audit and design of test automation frameworks

This skill turns the architecture and good-practice content of ISTQB CTAL-TAE v2.0 into a repeatable way of working. It covers two modes:

- **AUDIT**: an existing framework is assessed and the result is a scored report with evidence and a prioritized improvement plan.
- **DESIGN**: a new framework is proposed and the result is an architecture decision record (TAA) plus a working skeleton (TAF).

Talk to the user in their language. The reports and code comments follow the language of the repository unless the user asks otherwise.

## When not to use

- The question is whether to automate at all, what to automate first, or what the return on investment is. Audit area A1 only checks that an existing scope makes sense; it does not build the business case.
- A single automated test fails and the user wants to know why. That is failure analysis of one run, not an audit of the framework. Look at A7 and A9 only if the failure points to a recurring pattern.
- The task is to write or fix test code (new tests, a bug in a page object). This skill stops at the skeleton in DESIGN mode and at recommendations in AUDIT mode, and refactors only when asked.
- The subject is the design of performance, load or security tests as such. The skill checks whether the TAF can host such tests, not how to design them.
- The whole delivery pipeline is being designed (release strategy, environment provisioning, gates for non-test checks). A8 covers only where the automated tests run and whether they gate.

## Vocabulary (keep these terms apart)

- **gTAA**: a generic reference model. Its capabilities are test generation (optional), test definition, test execution and test adaptation. Interfaces lead to the SUT, test management, project management and configuration management.
- **TAA**: the concrete architecture chosen for *this* solution, i.e. the decisions.
- **TAF**: the reusable code and tools: harness, libraries and layers.
- **TAS**: the running solution for a specific SUT: TAF plus tests, data, environments and pipeline.

One TAF can serve several TAS. When a finding is reported, state which of the four it concerns.

Details: `references/architecture.md`.

## Workflow

### 1. Pick the mode

If the user points at code or a repository, the mode is AUDIT. If they describe a product and want a framework, it is DESIGN. If neither is clear, ask once.

### 2. Interview first, but don't interrogate

Ask the questions in `references/interview.md` in **small batches of 3–5**, with the most decisive questions first. Before asking anything, look at what is already available. If the repository can be read, answer what you can from it (language, runner, CI files, folder layout) and only *confirm* those answers with the user. Use AskUserQuestion when it is available and the answers can be listed. Stop asking once the answers would no longer change the recommendation.

Unanswered questions must not stop the work. Record every gap as an assumption **A-n** with its impact and keep going. Turn a gap into an open question **Q-n** only when the answer could change a layer boundary, the scripting approach, a tool-dependent decision or where a suite runs in the pipeline; mark each Q-n as blocking or not and name the A-n it would confirm. If nobody is there to answer, finish the work on the assumptions and list the open questions in the output. Format: `references/interview.md`.

The interview has to settle at least these points:
- the SUT and its interfaces (UI, API, mobile, desktop, embedded, messages)
- the expected lifetime and scale of the TAS (PoC, pilot, long-lived, several SUTs or teams)
- who writes the tests (developers, TAEs, analysts or business users), because this drives the choice of approach
- the stack and constraints (language, tools, CI, environments, test data, regulations)
- the main pain point (flaky tests, maintenance cost, slow runs, unreadable reports, nobody trusts the results)

### 3a. AUDIT

1. **Map the structure.** List the folders and files and assign each one to a layer: Test Scripts, Business Logic or Core Libraries. Also identify the composition root (conftest, fixtures, hooks, DI setup), which wires the layers together. If the mapping is unclear, show your proposed mapping and ask.
2. **Run the scanner** when the code is on disk:
   ```bash
   python3 scripts/layer_check.py <repo-root> --format md            # auto-detect layers
   python3 scripts/layer_check.py <repo-root> --config taf-layers.json # explicit mapping
   ```
   The scanner reports dependency-direction violations, tool or driver calls outside Core, business terms inside Core, fixed sleeps, hard-coded URLs and credentials, brittle locators and tests without assertions. Its output is **evidence, not a verdict**. Open the flagged lines and confirm each one before it goes into the report. Drop false positives and say how many you dropped.
3. **Go through the checklist** in `references/audit-checklist.md`, one area after another. Each check needs evidence (`path:line`, a config value or a user answer) or the marker "not verifiable". Never mark a check as passed on the basis of assumption.
4. **Score** each area from 0 to 3 on the maturity scale defined in the checklist, then decide the overall verdict.
5. **Report** using `references/report-template.md`. Present findings with the most important first. Each finding states the observation, the evidence, the effect, a recommendation and the CTAL-TAE reference. Close with a short plan (quick wins, next sprint, strategic). Use a recognised refactoring move for every structural problem, e.g. "extract the business operation `book_room()` from the test into `business/`".

### 3b. DESIGN

1. Use the interview answers to choose and justify:
   - the number of layers (see "How many layers" in `architecture.md`, and don't add layers without a reason)
   - the scripting approach: structured, data-driven, keyword-driven, BDD, or a mix
   - the patterns: page object, flow model, facade and others
   - the interface to the SUT: preferably API or service level for setup and checks, UI only where the UI itself is under test
   - logging (with agreed log levels, see `references/pilot-and-deployment.md`), reporting, configuration and CI/CD integration
2. Write the **TAA decision record**: each decision with its context, the options considered, the choice and its consequences.
3. Generate the **skeleton** from `references/design-blueprint.md` for the chosen stack: folder layout, one Core adapter, one business operation, one test, configuration, logging and a CI job. Keep it small enough to run, and run it when an environment is available.
4. Plan the **pilot** with `references/pilot-and-deployment.md`: what it must prove, which options or prototypes it compares, a time box with checkpoints, the skeleton running in the pipeline from the start, 3–5 measurable success criteria, and who decides at the end whether to continue, change course or stop. For a PoC, the PoC itself is the pilot; it still gets written success criteria.
5. List the **deployment risks** of this TAS, each with a mitigation and an owner: firewall openings, resource use on agents, network reliability, real devices, and the technical risks of packaging, logging, test structuring and updating.
6. Add a **"Definition of Done for the TAF"** taken from the audit checklist, so that the team can audit itself later.

## Non-negotiable layer rules (both modes)

1. **Test scripts say WHAT, never HOW.** They call business operations and assert outcomes. There are no locators, drivers, HTTP clients or sleeps in tests.
2. **Business logic speaks the domain language.** Page objects, flows, keywords, step definitions and domain operations go here. This layer reaches the SUT only through Core, never through the tool API directly.
3. **Core libraries know the technology and nothing of the domain.** Drivers, adapters, HTTP and DB clients, waits, logging, configuration, reporting and data helpers go here. Core must be reusable for another SUT. A product name, price rule, room name or discount in Core is a defect.
4. **Dependencies point down only:** Tests → Business → Core. Core never imports Business or Tests, and Business never imports Tests.
5. **One place per change:** when a locator changes, one Core or page-object entry changes; when a business rule changes, one Business entry changes. If a single change has to be made in many places, report it.

Where a page-object assertion belongs is debated. The default here is that page objects *return state* and tests *assert*. Only report assertions inside page objects when they hide what the test verifies.

## Quality bar for the output

- Each finding comes with evidence. When you infer something, say so.
- Separate what applies to the syllabus from what is your own engineering opinion. Label the latter "practice, not syllabus".
- Use paraphrase; never copy syllabus text verbatim. Cite learning objectives by number, e.g. "CTAL-TAE 3.1.3".
- Scale the work to the context. A PoC with 10 tests doesn't need three layers and a keyword engine. Say so instead of over-engineering.
- In AUDIT mode, never refactor the user's code without being asked. Offer it as the next step.
- Close every report and every design with **Assumptions & open questions** (A-n, Q-n), or say that there are none.

## Files

Read a reference when the step needs it, not all of them up front.

| File | Read when |
|---|---|
| `references/interview.md` | Step 2: the questions, their order, what each answer changes, and the A-n / Q-n format |
| `references/architecture.md` | Step 3a.1 to map the structure and step 3b.1 to choose layers, approach and patterns; also whenever it is unclear where something belongs |
| `references/audit-checklist.md` | Steps 3a.3–3a.4: the 11 audit areas, maturity scale, verdict and severities |
| `references/pilot-and-deployment.md` | Steps 3b.4–3b.5, audit area A11 and the log-level check in A7 |
| `references/design-blueprint.md` | Steps 3b.2, 3b.3 and 3b.6: TAA decision record, skeletons for Python/pytest, TypeScript/Playwright and Java/JUnit, CI job, TAF Definition of Done |
| `references/report-template.md` | Step 3a.5, when writing the audit report |
| `scripts/layer_check.py` | Step 3a.2, when the code is on disk (static scanner for Python, JS/TS, Java, C#; no dependencies, Python 3.8+) |
| `taf-layers.example.json` | Step 3a.2, when folder names don't reveal the layers and an explicit mapping is needed |
