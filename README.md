# TAF_skill — taf-architect

An agent skill for **auditing and designing test automation frameworks (TAF)**. It follows the layered architecture and good practices taught in the ISTQB® Certified Tester Advanced Level – Test Automation Engineering (CTAL-TAE) v2.0 syllabus.

What it does:

1. **Interviews you first.** It asks short batches of questions about the SUT, the goal and lifetime of the automation, who writes the tests, the stack and the main pain point. It doesn't ask for anything it can read from the repository itself.
2. **AUDIT mode.** It maps the code onto the layers *Test Scripts → Business Logic → Core Libraries* and runs a static scanner. It then checks 11 areas: context, architecture, approach, patterns, robustness, data, logging, CI/CD, verification, improvement, and pilot and deployment. The result is a scored report in which every finding comes with evidence (`path:line`) and a CTAL-TAE reference.
3. **DESIGN mode.** It writes an architecture decision record (TAA), generates a minimal runnable skeleton (Python/pytest, TypeScript/Playwright or Java/JUnit), a pilot plan with deployment risks and a "Definition of Done" for the framework.

## The core rules it checks

| Rule | Example of a violation |
|---|---|
| Tests say *what*, never *how* | `page.locator("#submit").click()` inside a test |
| Business logic goes through Core | A page object calls `driver.find_element` directly |
| Core knows technology, not the domain | `def apply_discount()` in `core/` |
| Dependencies point down only | `core/ui.py` imports `pages.login` |
| One place per change | The same locator appears in 12 tests |

## The scanner

`taf-architect/scripts/layer_check.py` has no dependencies and needs Python 3.8+. It supports Python (AST-based), JS/TS, Java and C#.

```bash
python3 taf-architect/scripts/layer_check.py path/to/repo                        # auto-detect layers from folder names
python3 taf-architect/scripts/layer_check.py path/to/repo --config taf-layers.json
python3 taf-architect/scripts/layer_check.py path/to/repo --domain-terms room,reservation --format json
python3 taf-architect/scripts/layer_check.py path/to/repo --fail-on high         # use as a CI gate
```

Rules: `LAYER_UPWARD`, `LAYER_SKIP`, `TOOL_IN_TESTS`, `TOOL_CALL_IN_TESTS`, `TOOL_IN_BUSINESS`, `TOOL_CALL_IN_BUSINESS`, `DOMAIN_IN_CORE`, `FIXED_SLEEP`, `HARDCODED_URL`, `HARDCODED_DATE`, `HARDCODED_SECRET`, `BRITTLE_LOCATOR`, `NO_ASSERTION`.

The scanner is heuristic. Its findings are evidence for a reviewer, not a verdict, and the skill tells the agent to confirm each one. For permanent enforcement, use an architecture linter such as ArchUnit, import-linter or dependency-cruiser (see `taf-architect/references/design-blueprint.md`).

## Build and install

```bash
./build.sh            # -> dist/taf-architect.skill (zip of taf-architect/)
```

- **Claude apps:** upload `dist/taf-architect.skill` (or the released `.skill` file) as a skill.
- **Claude Code:** copy `taf-architect/` to `~/.claude/skills/taf-architect/` (personal) or `.claude/skills/taf-architect/` (project).
- **Other agents:** `SKILL.md` and `references/` are plain Markdown and can be used as a system prompt or knowledge pack.

## Repository layout

```
taf-architect/                     the skill (source, unpacked)
  SKILL.md                         workflow, layer rules, quality bar
  references/interview.md          questions, order, what each answer changes
  references/architecture.md       gTAA, TAA/TAF/TAS, layers, approaches, patterns
  references/audit-checklist.md    11 areas, maturity scale 0–3, severities
  references/pilot-and-deployment.md  pilot plan, deployment risks, log levels
  references/design-blueprint.md   TAA record, skeletons, CI job, TAF DoD
  references/report-template.md    audit report structure
  scripts/layer_check.py           static scanner
  taf-layers.example.json          explicit layer mapping example
CHANGELOG.md                       version history
build.sh                           packages the skill into dist/taf-architect.skill
taf-architect.skill                prebuilt package (latest build)
.github/workflows/build.yml        CI: scanner smoke test + build artifact
```

## Disclaimer

ISTQB® is a registered trademark of the International Software Testing Qualifications Board. This project is not affiliated with or endorsed by ISTQB®. Its content is an independent paraphrase of publicly available concepts and contains no syllabus text. Learning objectives are cited by number only, e.g. "CTAL-TAE 3.1.3". For exam preparation, use the official syllabus.

## License

Apache License 2.0, see `LICENSE` and `NOTICE`. When you redistribute this skill or a modified version, keep the `NOTICE` file and mark the files you changed.
