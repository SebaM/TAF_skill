# Design blueprint

Use after the interview. Produce: (1) TAA decision record, (2) skeleton, (3) pilot plan and deployment risks, (4) TAF Definition of Done.
Adapt names to the domain language of the SUT. Keep the skeleton minimal but runnable.

## 1. TAA decision record (template)

```markdown
# TAA — <project>
| # | Decision | Context | Options considered | Choice | Consequences |
|---|---|---|---|---|---|
| D1 | Number of layers | long-lived, 2 teams | scripts only / 2 / 3 | 3 layers | Core as shared package |
| D2 | Scripting approach | testers + BA write scenarios | structured / KDT / BDD | BDD on Business layer | steps reviewed by TAE |
| D3 | SUT interface for setup | REST API available | UI / API / DB | API | UI only for UI behaviour |
| D4 | Patterns | 30+ screens | POM / screenplay | POM + flow model | |
| D5 | Locator strategy | dev team agrees | CSS / XPath / test IDs | data-testid | SUT change request |
| D6 | Waiting | async UI | sleeps / explicit waits | condition-based in Core | |
| D7 | Logging & reporting | CI + managers | console / JUnit+HTML | JUnit XML + HTML trend | |
| D8 | CI integration | GitHub Actions | nightly only / gated | smoke gate on PR, regression nightly | |
| D9 | Test data | shared DB | fixtures / API builders | API builders + cleanup | |
| D10 | Config & secrets | 3 envs | files / env vars | env vars + one config module | |
| D11 | Pilot | new tool, approach still open | none / 1 prototype / 2 prototypes | 2 prototypes, 3 weeks, in CI from week 1 | decision with test manager against written criteria |
| D12 | Log levels | CI + local debugging | tool default / agreed table | INFO in CI, DEBUG artifact on failure | levels as in pilot-and-deployment.md |
```

## 2. Skeletons

### Python · pytest · Playwright/requests
```
taf/
  core/                 # technology only — no domain words
    config.py           # env vars → settings object
    log.py              # logger with test-id context
    ui.py               # UiDriver: open, fill(testid), click(testid), text_of(testid), wait_for(...)
    api_client.py       # ApiClient: get/post with base_url, auth, logging
  business/             # domain language; uses core only
    pages/booking_page.py
    flows/booking_flow.py
    data/builders.py    # relative dates, unique names
  tests/
    test_booking.py     # WHAT + assertions only
  conftest.py           # composition root: create core objects, inject into business
  pytest.ini
.github/workflows/tests.yml
```
```python
# business/flows/booking_flow.py
class BookingFlow:
    def __init__(self, ui, api):
        self.ui, self.api = ui, api
    def book_via_ui(self, room, hours):
        self.ui.open("/")
        self.ui.select("room", room)
        self.ui.fill("hours", hours)
        self.ui.click("submit")
        return self.ui.text_of("result")
    def create_via_api(self, room, days_ahead=7):
        return self.api.post("/api/reservations", json={"room": room, "date": in_days(days_ahead)})

# tests/test_booking.py
def test_booking_shows_price(booking):
    message = booking.book_via_ui(room="ODRA", hours=2)
    assert "200.00" in message
```

### TypeScript · Playwright Test
```
src/core/        (driver.ts wrapper over Page, apiClient.ts, config.ts, logger.ts)
src/business/    (pages/*.ts, flows/*.ts, data/*.ts)
tests/           (*.spec.ts — call flows, use expect)
fixtures.ts      (test.extend: build core → inject business)  ← composition root
playwright.config.ts
```
Rule: `*.spec.ts` imports from `fixtures.ts` and `src/business` only; `page.locator` appears only in `src/core` (or page objects if the team decides page objects are the adapter — record it as a TAA decision).

### Java · JUnit 5 · Selenium/REST Assured
```
src/test/java/com/acme/taf/core/       (DriverFactory, UiActions, ApiClient, Config, Log)
src/test/java/com/acme/taf/business/   (pages/, flows/, data/)
src/test/java/com/acme/tests/          (*Test.java)
src/test/java/com/acme/taf/TestBase or JUnit extension  ← composition root
```
Enforce with ArchUnit *(practice)*:
```java
layeredArchitecture().consideringAllDependencies()
  .layer("Tests").definedBy("..tests..")
  .layer("Business").definedBy("..taf.business..")
  .layer("Core").definedBy("..taf.core..")
  .whereLayer("Tests").mayNotBeAccessedByAnyLayer()
  .whereLayer("Business").mayOnlyBeAccessedByLayers("Tests")
  .whereLayer("Core").mayOnlyBeAccessedByLayers("Business", "Tests");
```
Python equivalent: `import-linter` with a `layers` contract; JS/TS: `dependency-cruiser` or ESLint `no-restricted-imports`. Recommend one of these to move A2 from score 2 to 3.

## 3. Optional layers by approach
- **Data-driven:** `tests/data/*.csv|json` + a parametrised test calling Business.
- **Keyword-driven:** `business/keywords.py` (one keyword = one business operation) + tables in `tests/`.
- **BDD:** `features/*.feature` (Tests) + `business/steps/` (step definitions calling flows; no tool calls in steps).

## 4. CI job (minimal, GitHub Actions example)
```yaml
name: tests
on: [pull_request]
jobs:
  smoke:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install -r requirements.txt && playwright install --with-deps chromium
      - run: pytest -m smoke --junitxml=reports/junit.xml
      - uses: actions/upload-artifact@v4
        if: always()
        with: { name: reports, path: reports/ }
```

## 5. Pilot plan and deployment risks
Fill in with `pilot-and-deployment.md`.

| Pilot element | Plan |
|---|---|
| Questions to answer | |
| Options / prototypes compared | |
| Time box and checkpoints | |
| Pipeline integration | |
| Success criteria (3–5, measurable) | |
| Decision by (who, when) | |

| Deployment risk | Applies? | Mitigation | Owner |
|---|---|---|---|
| Firewall openings / ports | | | |
| Agent resources | | | |
| Network reliability | | | |
| Real devices | | | |
| Packaging | | | |
| Logging | | | |
| Test structuring | | | |
| Updating (agents, devices) | | | |

## 6. TAF Definition of Done (hand to the team)
- New test calls Business only; no locators/tool calls/sleeps in tests.
- New Business operation goes through Core; named in domain language.
- Core changes come with Core tests runnable without the SUT.
- Every test asserts; runs independently and in parallel.
- Data created and cleaned by the test; no fixed dates.
- Logs carry test ID and use the agreed levels; failures attach screenshot/request log and keep DEBUG output.
- Layer rules enforced by an automated check in CI.
