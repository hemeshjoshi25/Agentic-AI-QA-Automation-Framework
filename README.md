# Agentic AI QA Automation Framework (Skills + Playwright MCP + pytest-bdd)

A **Skills-first, multi-agent QA Automation Framework** powered by **Playwright MCP (`@playwright/mcp`)**, paired with an **Agentic Spec-Driven `pytest-bdd` + Page Object Model (POM)** regression suite in `automation_suite/`.

---

## Architecture & Multi-Agent Hierarchy

Entry rules live in [AGENTS.md](AGENTS.md), which routes QA tasks to [.agent/ORCHESTRATOR.md](.agent/ORCHESTRATOR.md) sitting above `.agent/skills/`:

| Role | Path | Responsibility |
| :--- | :--- | :--- |
| **Repo Rules & Router** | [AGENTS.md](AGENTS.md) | Repo-wide guardrails, folder boundaries, and routing |
| **Orchestrator** | [.agent/ORCHESTRATOR.md](.agent/ORCHESTRATOR.md) | Top-level QA Lead: fans out parallel Runners, CI/local heal triggers, worktree PRs |
| **Story Workflow** | [.agent/skills/qa-story-workflow/SKILL.md](.agent/skills/qa-story-workflow/SKILL.md) | Jira/ADO `In Testing` & `Resolved` defect lifecycle, Zephyr sync, `@mention` replies |
| **Planner** | [.agent/skills/qa-planner/SKILL.md](.agent/skills/qa-planner/SKILL.md) | Explores live URLs via Playwright MCP and authors `guides/*.md` + `test_data/` |
| **Runner** | [.agent/skills/qa-runner/SKILL.md](.agent/skills/qa-runner/SKILL.md) | Executes `guides/*.md` via **Observe → Think → Act → Verify** |
| **Triager** | [.agent/skills/qa-triager/SKILL.md](.agent/skills/qa-triager/SKILL.md) | Classifies failures (*App Bug*, *Script / Selector Drift*, *Flake*, *Env*) |
| **Healer** | [.agent/skills/qa-healer/SKILL.md](.agent/skills/qa-healer/SKILL.md) | Triggered by `heal_trigger.json` when Triager confirms *Script / Selector Drift* |
| **Exporter** | [.agent/skills/qa-exporter/SKILL.md](.agent/skills/qa-exporter/SKILL.md) | Promotes passing `deterministic: true` guides into `automation_suite/` |

> **Interactive Project Graph**: Open [graph.html](graph.html) in a browser to explore this project's architecture layers, workflows, file dependencies, and method call graph.

---

## Repository Structure

```text
.
├── AGENTS.md                        # Always-on project rules & router
├── requirements.txt                 # Pinned Python dependencies
├── .env.example                     # Multi-env, role credentials, ALM/Zephyr & email settings
├── mcp_config.example.json          # Playwright MCP (@playwright/mcp) server config
├── .agent/
│   ├── ORCHESTRATOR.md              # Top-level multi-agent QA coordinator
│   └── skills/                      # Specialist worker skills
├── guides/                          # Staging natural-language guides for active stories & exploratory QA
│   └── _template.md
├── test_data/                       # Staging JSON data for active stories
├── reports/                         # Agentic evidence, triage reports & ALM state
└── automation_suite/                # Promoted deterministic pytest-bdd + POM suite
    ├── pytest.ini                   # --strict-markers & registered BDD tags
    ├── conftest.py                  # Shared browser, cached auth (.cache/), failure artifacts & common steps
    ├── config/settings.py           # .env loader, multi-env/role profiles & test_data loader
    ├── test_data/orangehrm_data.json
    ├── locators/                    # Parameterized <<placeholder>> CommonLocators & module locators
    ├── utils/heal_context.py        # @heal_context call-chain + locator intent tracker
    ├── features/                    # Gherkin .feature files (@smoke/@regression/@positive/@negative/@ui/@api/@unauthenticated)
    ├── pages/                       # Page Object Model (POM) classes
    ├── step_defs/                   # pytest-bdd step definitions
    ├── reports/                     # Generated run reports, JUnit XML, logs & heal_trigger.json (gitignored)
    └── run_regression.py            # CLI runner with --suite filtering, attempt tracking & heal trigger
```

---

## Setup & Running the `pytest-bdd` Suite

```bash
pip install -r requirements.txt
playwright install chromium

# PR gate (fast smoke tests only)
python automation_suite/run_regression.py --suite smoke

# Full regression suite (default)
python automation_suite/run_regression.py --suite all

# Filter by polarity or layer
python automation_suite/run_regression.py --suite negative
python automation_suite/run_regression.py --suite ui
```

- Writes `automation_suite/reports/latest_regression_report.md`, `latest_run.log`, and `junit.xml`.
- On any failure, captures full-page screenshot, Playwright `trace.zip`, browser console/HTTP error log, and full `@heal_context` business/locator intent chain into `automation_suite/reports/heal_trigger.json` (enforcing max 2 heal attempts).
