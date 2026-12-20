# Architecture reference

Paraphrased from the concepts of ISTQB® CTAL-TAE v2.0 (chapter 3) plus common engineering practice.
Practice that goes beyond the syllabus is marked *(practice)*.

## gTAA — generic model (CTAL-TAE 3.1.1)

A reference model, not code. It lists capabilities an automation architecture should cover:

| Capability | Question it answers | Notes |
|---|---|---|
| Test generation | Where do test cases come from? | Optional. E.g. model-based generation. |
| Test definition | What do we test? | Test cases, suites, data, step/keyword libraries; independent of the SUT technology and the tool. |
| Test execution | Who runs it and records results? | Runner/harness, logging, reporting. |
| Test adaptation | How do we touch the SUT? | Adapters to UI, API, protocols, services, simulators. The **only** part that knows SUT technology. |

Interfaces around it: SUT, test management, project management, configuration management.

Mnemonic used in training: *where from → what → who → how*. A change of SUT technology should affect adaptation only.

## gTAA → TAA → TAF → TAS

| Term | What it is | Analogy |
|---|---|---|
| gTAA | Generic reference model | Standard house type |
| TAA | Architecture of this solution: layers, components, interfaces, decisions | The plan of your house |
| TAF | Reusable framework: harness + libraries | Prefabricated parts and tools |
| TAS | Deployed solution for a given SUT: TAF + tests + data + environment + pipeline | The house built and connected |

Audit findings should say which level they concern: a wrong decision (TAA), bad reusable code (TAF), or a problem of this deployment (TAS).

## Layers of a TAF (CTAL-TAE 3.1.3)

| Layer | Responsibility | Typical content | Must NOT contain |
|---|---|---|---|
| **Test Scripts** | What is tested and expected | Test cases, assertions, test data references, tags | Locators, driver/HTTP calls, sleeps, setup plumbing |
| **Business Logic** | Domain operations and flows | Page objects, flow model, facades, keywords, step definitions, domain data builders | Direct tool calls (`page.locator`, `driver.find_element`, `requests.post`) — goes via Core |
| **Core Libraries** | Technology, reusable for any SUT | UI driver wrapper, API/DB clients, waits, retry, config, logging, reporting, date/data utils | Domain names, business rules, product-specific values |

**Composition root** *(practice)*: fixtures/hooks/DI config (`conftest.py`, `globalSetup`, Spring/Guice config, SpecFlow hooks) that create Core objects and inject them into Business. It may import every layer; it should contain no test logic.

### Dependency rule
```
Test Scripts ──► Business Logic ──► Core Libraries ──► tool / SUT
```
- Upward imports are violations (Core → Business, Business → Tests).
- Skipping is a smell: Tests → Core directly (except neutral helpers like assertion utils or config — decide per case and state it).
- A shared Core may serve several TAFs/SUTs; then it needs its own version and tests.

### Where does it go? — common placement questions

| Item | Layer | Comment |
|---|---|---|
| Locator `data-testid="submit"` | Business (page object) or Core (if generic map) | Never in tests. |
| "Discount is 15% for code ISTQB" | Test data / test oracle (Tests or data files) | Not in Core. Business may compute expected values only if it is test-side domain knowledge, clearly named. |
| `wait_for_text()` | Core | Condition-based waiting. |
| `book_room(room, hours)` | Business | Domain operation. |
| HTTP client with auth and logging | Core | |
| Create a reservation via API as precondition | Business (uses Core client) | |
| Logger, screenshot on failure | Core (+ hook in composition root) | |
| Environment URLs, credentials | Config (Core) + secrets store / env vars | Never hard-coded. |
| Keyword `Book Room` table | Tests (table) + Business (keyword implementation) | |

## How many layers?

- Each layer needs one clear purpose; one layer per concern makes the design complicated — keep the count small (3.1.3).
- **PoC / prototype** (short-lived, few tests, question is "can the tool drive this SUT?"): scripts only is acceptable.
- **Pilot / small stable scope**: scripts + one shared library of steps.
- **Long-lived, several SUTs or teams**: three layers; Core shared.
- **More than three**: only when each extra layer has a distinct responsibility (e.g. separate keyword layer for business users).

## Scripting approaches (CTAL-TAE 3.1.4)

| Approach | Fits when | Watch out |
|---|---|---|
| Capture/playback | Quick exploration, learning a tool | Brittle, no reuse; not a long-term TAF |
| Linear scripting | Very small, throw-away | Duplication, hard to maintain |
| Structured scripting | Code-first teams; base for all others | Needs libraries and layers |
| Data-driven | Same flow, many data variants | Keep data external and readable |
| Keyword-driven | Non-programmers define tests; TAEs maintain keywords | Keyword sprawl; needs governance |
| BDD | Shared understanding with business, living documentation | Steps that hide too much or duplicate; Gherkin ≠ automation |
| TDD | Developing the TAF itself (and SUT units) | Applies to framework code too |

## Design principles and patterns (CTAL-TAE 3.1.5)

- **SOLID** applied to TAF code: single responsibility of page objects/clients, open–closed for new reporters/adapters, dependency inversion (Business depends on Core abstractions; Core injected).
| Pattern | What it does | Layer | Example |
|---|---|---|---|
| Page Object | One class per page or component; exposes operations and state, hides locators | Business | `LoginPage.sign_in(user)`, `LoginPage.error_text()` |
| Flow Model | Multi-page business flow composed of page objects (a facade over facades); tests call flows | Business | `CheckoutFlow.buy(product, card)` |
| Facade | One simple entry point over a group of objects or a subsystem | Core (technical) or Business (domain) | `UiDriver` over the tool (Core); `Booking` over UI + API (Business) |
| Singleton | One shared instance of something expensive, e.g. the driver session | Core, created in the composition root | Prefer one instance per test or worker via fixtures over a global singleton, or parallel runs share state *(practice)* |
| Builder *(practice)* | Readable test data with sensible defaults | Business (`data/`) | `a_booking().for_room("ODRA").build()` |
| Factory *(practice)* | Creates drivers or clients per configuration | Core | `DriverFactory.create(config)` |
| Strategy *(practice)* | Swaps behaviour per environment or platform | Core | different authentication per environment |
| Decorator *(practice)* | Adds logging, retry or timing around operations | Core | `@logged` on client methods |

Rules for patterns:
- A pattern earns its place only if it reduces the number of places to edit when the SUT changes, or makes tests easier to read. If it does neither, remove it *(practice)*.
- Locators live in page objects (or a Core locator map); tests never hold them.
- When a flow exists for an action, tests use the flow, not the page objects behind it *(practice)*.
- Every extra level of indirection costs debugging time; prefer a few clear layers over many thin ones.

## Maintainability practices (CTAL-TAE 4.3.1, 8.1.x)

Condition-based waits instead of fixed sleeps · stable locators (test IDs) · no hard-coded data, dates, URLs, credentials · independent tests with own setup/teardown (preferably via API) · coding standards and static analysis for testware · meaningful names · small functions · consolidate duplicated functions · restructure testware after SUT changes · monitor and remove flakiness.
