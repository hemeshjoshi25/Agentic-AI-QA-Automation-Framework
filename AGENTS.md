# Repository Agent Instructions

This repository is a **Skills-first, multi-agent Playwright MCP QA Automation Framework** paired with a deterministic **`pytest-bdd` + Page Object Model (POM)** suite in `automation_suite/`.

## Routing
- For any QA execution, exploration, triage, healing, or regression task, activate **`.agent/ORCHESTRATOR.md`** (top-level coordinator above `.agent/skills/`).
- For Jira / ADO story testing (`In Testing`), defect re-testing (`Resolved`), Zephyr sync, or ticket `@mention` replies, route via **`.agent/skills/qa-story-workflow/SKILL.md`**.

## Folder Boundaries
- `.agent/ORCHESTRATOR.md` — Top-level QA Lead / multi-agent coordinator.
- `.agent/skills/` — Specialist worker skills (`qa-story-workflow`, `qa-planner`, `qa-runner`, `qa-triager`, `qa-healer`, `qa-exporter`).
- `guides/` — Staging natural-language guides for active stories (`story_<ticket_id>.md`) and exploratory tests.
- `test_data/` — Staging JSON data for active stories (`story_<ticket_id>.json`).
- `reports/` — Agentic evidence, triage reports (`triage_*.md`), and ALM state (`alm_comment_state.json`, `alm_dry_run_*.json`).
- `automation_suite/` — Promoted deterministic `pytest-bdd` + POM suite (`features/`, `locators/`, `pages/`, `step_defs/`, `test_data/`, `utils/`, `config/`, `reports/`).

## Repo-Wide Guardrails
1. **Business Intent Across Every Layer**: Keep `business_intent` flowing end-to-end—Gherkin scenarios → `step_defs/` → `@heal_context` on every Page Object class/method → `LocatorSpec` (`intent=...`). Never put raw Playwright locators in `step_defs/`.
2. **Parameterized Locators**: Reuse `CommonLocators` (`<<param>>` templates) in `automation_suite/locators/common_locators.py` before adding module-specific structural locators.
3. **Strict Markers & Suite Separation**: All Gherkin tags must be registered in `automation_suite/pytest.ini` (`--strict-markers`). Use `@smoke` for fast PR gates (`--suite smoke`) and `@regression` for full runs (`--suite all`), plus `@positive`/`@negative`, `@ui`/`@api`, and `@unauthenticated` when starting logged out.
4. **Never Heal Real Bugs**: `qa-healer` may only patch `Script / Selector Drift` confirmed by `qa-triager` (max 2 attempts). Never heal `App Bug` or `Environment` failures.
5. **Git & Secrets**: Never commit `.env`, `.auth_state.json`, or generated `automation_suite/reports/` outputs. Autonomous `qa-healer` / `qa-exporter` edits must go to a `qa-bot/*` branch and open a PR—never push directly to `main`.
6. **Clarification Rule**: Log non-blocking ambiguities and continue executing; stop immediately and wait for user input only on hard blockers (missing required credentials, CAPTCHA/2FA, unreachable environment, conflicting critical AC).
