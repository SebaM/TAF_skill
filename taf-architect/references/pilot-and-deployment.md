# Pilot and deployment

Paraphrased from the concepts of ISTQB® CTAL-TAE v2.0 (4.1.1, 4.2.1) plus common engineering practice.
Practice that goes beyond the syllabus is marked *(practice)*.

Read this in DESIGN steps 4–5, for audit area A11 and for the log-level check in A7.

## 1. Pilot plan (CTAL-TAE 4.1.1)

A pilot is short, but it sets the direction of the whole automation effort, so decide up front what it has to answer.

| Element | What to settle |
|---|---|
| Questions to answer | E.g. can the tool drive this SUT, is the chosen approach maintainable, can the tests run unattended in the pipeline |
| Options compared | Languages, open-source or commercial tools, test levels, a handful of representative test cases, the scripting approach |
| Prototypes | Build more than one where the choice is open, so that pros and cons are visible side by side |
| Time box and checkpoints | A fixed duration with regular progress reviews to catch risks early |
| Pipeline from day one | Put the pilot code into the pipeline straight away; it exposes problems in the SUT, the TAS and the tool integration while they are still cheap |
| Non-technical factors | Skills and experience of the team, team structure, licences and company rules, the test types and levels planned later |
| Evaluation | Test automation engineers and test managers judge the result and decide: continue, change course or stop |

Success criteria *(practice)*: write 3–5 measurable criteria before the pilot starts, for example:
- one representative end-to-end test runs unattended in the pipeline on every merge;
- a simulated UI change is absorbed by editing one place;
- the pilot suite finishes within <n> minutes and gives the same result over 10 consecutive runs;
- a person new to the TAF adds a test by following the README alone.

Record the result of each criterion and the decision in the TAA decision record (D11).

For a PoC, the PoC itself is the pilot: it still needs written questions and success criteria *(practice)*.

## 2. Deployment risks (CTAL-TAE 4.2.1)

### Environment and infrastructure

Strictly speaking these are not automation tasks, but quality gates built on the tests are only as reliable as these conditions, so the TAE has to make sure they hold.

| Risk | What to check | Typical mitigation *(practice)* |
|---|---|---|
| Firewall openings | Ports and routes between agents, the SUT, databases, grids and tool services | Request them during the pilot; keep the list in the repository |
| Resource use | CPU and memory on agents and test machines, especially under parallel runs | Measure during the pilot; size the agents; cap parallelism |
| Network reliability | A stable connection between runner, SUT and devices | Run close to the SUT; make network errors distinguishable from test failures in the logs |
| Real devices (e.g. mobile) | Powered on, enough battery for the whole run, on the network, able to reach the SUT | Device health check before the suite; charging racks or a device farm |

### Technical

| Area | What matters |
|---|---|
| Packaging | Testware is versioned as carefully as the SUT; shared parts (e.g. Core) can be published to an internal or cloud repository for reuse |
| Logging | Logs are the main source of information about a run; agree the levels (section 3) |
| Test structuring | The harness and its fixtures control the environment and data: preconditions and postconditions, sensible grouping into suites, atomic and repeatable tests |
| Updating | Automatic updates of agents or harnesses and OS or app version changes on devices are among the most common causes of sudden failures; pin versions, plan upgrades, keep the device configuration documented |

## 3. Log levels (CTAL-TAE 4.2.1)

| Level | Use it for |
|---|---|
| FATAL | An event that may abort the whole run (e.g. the SUT or the driver cannot be started) |
| ERROR | A step or check failed, so the test case fails |
| WARN | Something unexpected happened, but the test flow can continue |
| INFO | The main course of a test: which test, which step, which data |
| DEBUG | Detail not needed in normal logs, useful when investigating a failure |
| TRACE | Even more detail than DEBUG (raw requests, full page source, every wait poll) |

*(practice)*: INFO as the default level in CI, DEBUG output kept as an artifact for failed tests, and every log line carries the test ID.
