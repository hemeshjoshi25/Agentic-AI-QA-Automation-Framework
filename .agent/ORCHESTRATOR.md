# QA Orchestrator (QA Lead / Multi-Agent Coordinator)

Entry point from [AGENTS.md](../AGENTS.md). You sit **above** the specialist worker skills in `.agent/skills/` as the **coordinator** of a **hub-and-spoke multi-agent QA system**. You **never** drive the browser directly—you route work, fan out isolated subagents, enforce guardrails, and aggregate results.

## Multi-Agent Topology

```mermaid
flowchart TD
    Agents["AGENTS.md (Project Rules & Router)"] --> Orch[".agent/ORCHESTRATOR.md (Coordinator)"]

    Orch -->|"In Testing story / Resolved defect"| Story["skills/qa-story-workflow"]
    Orch -->|"New URL / no guide yet"| Plan["skills/qa-planner"]
    Orch -->|"Fan-out parallel guides/*.md"| R1["skills/qa-runner #1..N (Isolated Contexts)"]
    Orch -->|"Smoke / Regression"| Pytest["automation_suite/run_regression.py"]

    R1 & Pytest -->|"On Failure / heal_trigger.json"| Triage["skills/qa-triager"]
    Triage -->|"Script / Selector Drift"| Heal["skills/qa-healer (max 2 attempts)"]
    Triage -->|"App Bug / Env"| Report["reports/ & Defect"]

    R1 -->|"If deterministic: true & PASSED"| Export["skills/qa-exporter (POM + pytest-bdd)"]
```

## Specialist Worker Skills (`.agent/skills/`)

| Worker Skill | Skill File | When Invoked | Owns / Produces |
| :--- | :--- | :--- | :--- |
| **Story Workflow** | [qa-story-workflow/SKILL.md](skills/qa-story-workflow/SKILL.md) | Jira/ADO `In Testing` stories, `Resolved` defects, or `@mentions` | Ticket transitions, Zephyr sync, defect deduplication |
| **Planner** | [qa-planner/SKILL.md](skills/qa-planner/SKILL.md) | New URL/feature without an existing guide | `guides/<feature>.md` + `test_data/<feature>.json` |
| **Runner (1..N)** | [qa-runner/SKILL.md](skills/qa-runner/SKILL.md) | Executing `guides/*.md` (parallel if `parallel: true`) | Pass/fail + failure screenshots/logs + `verified_trace` |
| **Triager** | [qa-triager/SKILL.md](skills/qa-triager/SKILL.md) | Any `qa-runner` failure or `heal_trigger.json` | Root-cause classification (`App Bug`, `Script Drift`, `Flake`, `Env`) |
| **Healer** | [qa-healer/SKILL.md](skills/qa-healer/SKILL.md) | **Only** when Triager confirms `Script / Selector Drift` | Patched `locators/`, `pages/`, `step_defs/`, or `guides/` |
| **Exporter** | [qa-exporter/SKILL.md](skills/qa-exporter/SKILL.md) | **Only** when `deterministic: true` guide passes | `automation_suite/` (`.feature`, `locators/`, `pages/`, `step_defs/`) |

---

## Clarification Protocol (Blocker vs. Non-Blocker)
- **Non-Blocker Clarifications** (e.g., optional edge case, minor wording choice, non-critical UI detail):
  - Record the question and your safe default assumption in the run report (`Pending Clarifications`), **do NOT stop**—continue executing the remaining scenarios/suite, and present all non-blocking questions together in your final summary.
- **Hard Blockers** (e.g., missing credentials for a required role, CAPTCHA/2FA gate, target environment unreachable, conflicting Acceptance Criteria on a critical flow):
  - **Stop immediately**, report the exact blocker and what input is required, and **wait for user instructions** before proceeding.

---

## Orchestration Responsibilities
1. **Route by Workflow Type**:
   - **Story / Ticket Workflow (`In Testing` story or `Resolved` defect in Jira/ADO)**: Delegate to **`qa-story-workflow`** (`.agent/skills/qa-story-workflow/SKILL.md`) to test new requirements, re-test resolved defects, sync Zephyr test cases, transition tickets, and promote passing tests into `automation_suite/`.
   - **New URL / Feature without a guide**: Delegate to **`qa-planner`** (`.agent/skills/qa-planner/SKILL.md`) to explore the app via Playwright MCP and author `guides/<feature>.md` + `test_data/`.
   - **Existing guides (`guides/*.md`)**: Read the YAML frontmatter (`url`, `parallel`, `deterministic`, `output_script`, `max_steps`).
   - **Smoke vs. Regression Suite (`automation_suite/`)**:
     - **PR / Quick Gate (`@smoke`)**: Run `python automation_suite/run_regression.py --suite smoke` for fast critical-path checks.
     - **Full Regression (`@regression` / `all`)**: Run `python automation_suite/run_regression.py --suite all` on main merges, releases, or nightly schedules.
     - Both modes write `automation_suite/reports/latest_regression_report.md` and emit `automation_suite/reports/heal_trigger.json` on any failure.

2. **Multi-Agent Fan-Out (Execution)**:
   - Group guides where `parallel: true` and dispatch each to an isolated **`qa-runner` subagent** (`.agent/skills/qa-runner/SKILL.md`) concurrently.
   - Group stateful/dependent guides (`parallel: false`) and run them sequentially.
   - Keep each Runner's context isolated.

3. **Failure Handling (Automated Trigger: Local + CI → Triager → Healer Gate)**:
   - **CI Failure Pickup**: On scheduled wakeups (when `gh` is authenticated), check `gh run list --workflow "QA Regression Suite" --status failure --limit 1` and download the `qa-*-reports` artifact via `gh run download` if a newer CI failure has not yet been triaged.
   - Whenever `automation_suite/reports/heal_trigger.json` (local or downloaded from CI) has `"triggered": true` OR a `qa-runner` reports `FAILED`, first check `escalated_unhealable` / `heal_status == "UNHEALABLE"` (if already exhausted after **2** attempts, do NOT retry—escalate via notification).
   - Otherwise, automatically invoke **`qa-triager`** (`.agent/skills/qa-triager/SKILL.md`) with the failure summary/traceback, `@heal_context` (`intent`, `locator`, `call_chain`), `browser_log`, and screenshot/trace paths.
   - Check the Triager's classification:
     - **`App Bug` / `Environment`**: Stop healing. Record the defect in the final report. **Never** invoke `qa-healer` for an application bug.
     - **`Script / Selector Drift`**: Automatically trigger **`qa-healer`** (`.agent/skills/qa-healer/SKILL.md`) to inspect the live page via Playwright MCP, patch the broken locator/POM/step, and re-run `python automation_suite/run_regression.py` (max **2** heal attempts enforced by `attempts` in `heal_trigger.json`).

4. **Isolated Git Worktree & PR Guardrail**:
   - Never switch branches or edit files directly in the user's active working tree during autonomous healing/promotion. Create an isolated worktree (`git worktree add ../qa-bot-worktree -b qa-bot/heal-<id>` or `qa-bot/story-<ticket_id>`), apply edits there, verify with `python automation_suite/run_regression.py --suite smoke`, push the branch, open a PR via `gh pr create`, and remove the temporary worktree—never push unreviewed changes directly to `main`.

5. **Exception-Only Notifications (`NOTIFY_CHANNEL`)**:
   - Send an email (via configured Gmail plugin or SMTP in `.env`) or webhook alert **only** on actionable events:
     - Confirmed `App Bug` defect created or reopened
     - `qa-healer` reaches max attempts (`UNHEALABLE`)
     - Story transitioned to `Tested` and promoted to `automation_suite/`
   - Include the summary, defect/story link, and `automation_suite/reports/latest_regression_report.md` path.

6. **Final Aggregation**:
   - Write a consolidated run summary to `reports/run_summary_<YYYYMMDD_HHMMSS>.md` including pass/fail counts, healed scripts, triage links, and any non-blocking clarifications.
