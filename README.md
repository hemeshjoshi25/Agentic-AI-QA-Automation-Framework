# Agentic AI QA Automation Framework (Skills + Playwright MCP + pytest-bdd)

A **Skills-first, multi-agent QA Automation Framework** powered by **Playwright MCP (`@playwright/mcp`)**, paired with an **Agentic Spec-Driven `pytest-bdd` + Page Object Model (POM)** regression suite in `automation_suite/`.

---

## Architecture & Agents

| Agent | Skill | Role |
| :--- | :--- | :--- |
| **Orchestrator** | [.agent/skills/qa-orchestrator/SKILL.md](.agent/skills/qa-orchestrator/SKILL.md) | QA Lead: routes guides, fans out parallel Runners, runs regression & heal triggers |
| **Story Workflow** | [.agent/skills/qa-story-workflow/SKILL.md](.agent/skills/qa-story-workflow/SKILL.md) | Jira/ADO `In Testing` & `Resolved` defect lifecycle, Zephyr sync, `@mention` replies |
| **Planner** | [.agent/skills/qa-planner/SKILL.md](.agent/skills/qa-planner/SKILL.md) | Explores live URLs via Playwright MCP and authors `guides/*.md` |
| **Runner** | [.agent/skills/qa-runner/SKILL.md](.agent/skills/qa-runner/SKILL.md) | Executes `guides/*.md` via **Observe → Think → Act → Verify** |
| **Triager** | [.agent/skills/qa-triager/SKILL.md](.agent/skills/qa-triager/SKILL.md) | Classifies failures (*App Bug*, *Script / Selector Drift*, *Flake*, *Env*) |
| **Healer** | [.agent/skills/qa-healer/SKILL.md](.agent/skills/qa-healer/SKILL.md) | Triggered by `heal_trigger.json` when Triager confirms *Script / Selector Drift* |
| **Exporter** | [.agent/skills/qa-exporter/SKILL.md](.agent/skills/qa-exporter/SKILL.md) | Exports `deterministic: true` guides into `.feature` files, `step_defs/`, and POM `pages/` |

> **Interactive Project Graph**: Open [graph.html](graph.html) in a browser to explore this project's architecture layers, workflows, file dependencies, and method call graph.

---

## Deterministic `pytest-bdd` + POM Output (`automation_suite/`)

```text
automation_suite/
├── pytest.ini               # pytest-bdd config (bdd_features_base_dir = features)
├── conftest.py              # Shared Playwright page fixture & common Given/When/Then steps
├── config/
│   └── settings.py          # Multi-env/role settings & test_data loader
├── test_data/
│   └── orangehrm_data.json  # Non-tabular regression test data
├── locators/
│   ├── common_locators.py   # Parameterized <<placeholder>> LocatorSpec templates
│   └── orangehrm_locators.py
├── utils/
│   └── heal_context.py      # @heal_context metadata decorator for qa-healer
├── features/                # Gherkin .feature files (with @smoke/@regression/@ui/@api/@positive/@negative)
│   ├── auth.feature
│   ├── dashboard.feature
│   ├── admin.feature
│   ├── pim.feature
│   └── leave.feature
├── pages/                   # Page Object Model (POM) classes
│   ├── base_page.py
│   ├── login_page.py
│   ├── dashboard_page.py
│   ├── admin_page.py
│   ├── pim_page.py
│   └── leave_page.py
├── step_defs/               # pytest-bdd step definitions
│   ├── test_auth_steps.py
│   ├── test_dashboard_steps.py
│   ├── test_admin_steps.py
│   ├── test_pim_steps.py
│   └── test_leave_steps.py
├── reports/                 # Regression Markdown reports, JUnit XML & heal_trigger.json
└── run_regression.py        # Runs pytest-bdd suite, writes report & emits heal_trigger.json
```

---

## Running the `pytest-bdd` Regression Suite & Heal Trigger

```bash
python automation_suite/run_regression.py
```

- Generates `automation_suite/reports/latest_regression_report.md` and `junit.xml`.
- If **any** scenario fails, automatically writes `automation_suite/reports/heal_trigger.json` so `qa-orchestrator` triggers `qa-triager` → `qa-healer` to repair the broken POM locator/step and re-run.
