---
name: qa-story-workflow
description: Autonomous Story & Defect QA Lifecycle skill. Handles Jira/ADO stories in "In Testing", deduplicates linked defects, re-tests "Resolved" defects, syncs Zephyr test cases & statuses, manages test_data/, and promotes passing story tests into automation_suite/.
---

# QA Story Workflow (Jira / ADO + Zephyr + Defect Lifecycle + Test Data)

You manage the **end-to-end autonomous QA lifecycle for user stories and defects**—without extra Python orchestration scripts. `automation_suite/` remains the regression/smoke suite, and newly verified story tests + data are promoted into it only after passing.

## Mode & Guardrails
- **Live Board Mode**: Uses Jira / ADO + Zephyr MCP or CLI tools configured via `.env`.
- **Dry-Run / Offline Mode** (when no live board is connected): Reads/writes `reports/alm_dry_run_<ticket_id>.json` simulating ticket transitions, defect links, and Zephyr updates.
- **Flake Gate**: Before classifying any failure as `App Bug` or creating/reopening a defect, `qa-runner` must retry the failed step/scenario once to rule out transient timing flakes.

---

## Workflow A: New / Updated Story (`In Testing`)

1. **Pick Up Story & Test Data**:
   - Query Jira/ADO for stories in **`In Testing`** status (or accept `ticket_id`).
   - Extract Acceptance Criteria (AC) and target URL.
   - Check existing defects already attached to the story (record their `defect_id`, `status`, and `failure_signature` for deduplication).

2. **Generate Spec, Test Data & Sync to Zephyr**:
   - Invoke **`qa-planner`** (`.agent/skills/qa-planner/SKILL.md`) to explore the URL and create:
     - `specs/story_<ticket_id>.md`
     - `test_data/story_<ticket_id>.json` (inputs, credentials, boundary values, expected messages)
   - Upload/link each scenario as a **Zephyr Test Case** under the story (recording `zephyr_test_key`).

3. **Execute & Update Zephyr Status**:
   - Invoke **`qa-runner`** (`.agent/skills/qa-runner/SKILL.md`) with `specs/story_<ticket_id>.md` + `test_data/story_<ticket_id>.json`.
   - Update each **Zephyr Test Execution** status (`PASS` or `FAIL`) with execution log and failure screenshot.

4. **Triage, Defect Deduplication & Story Transition**:
   - **If ALL story scenarios PASS** (and no open/unresolved defects remain on the story):
     1. Transition the story from `In Testing` → **`Tested`**.
     2. **Promote to Regression Suite**: Invoke **`qa-exporter`** (`.agent/skills/qa-exporter/SKILL.md`) to promote the `.feature`, `automation_suite/locators/`, `automation_suite/pages/`, `automation_suite/step_defs/`, and `automation_suite/test_data/` entries.
     3. Run `python automation_suite/run_regression.py` to confirm the promoted test passes in the full suite.
   - **If ANY scenario FAILS**:
     1. Invoke **`qa-triager`** (`.agent/skills/qa-triager/SKILL.md`).
     2. If **`Script / Selector Drift`**: Invoke **`qa-healer`** to fix the spec/test and re-run before deciding story status.
     3. If **`App Bug`** (confirmed defect):
        - **Duplicate Defect Check**: Compare the failure signature/scenario against existing defects attached to the story.
          - **If a matching defect already exists**: Do **NOT** create a duplicate bug. Append a comment with the latest evidence/screenshot, update the failing Zephyr test execution to `FAIL` linked to that existing `defect_id`, and update the failing test/spec if AC changed.
          - **If no matching defect exists**: Create a new **Defect / Bug** ticket linked to the story (reproduction steps, expected vs. actual, console/network logs, screenshot) and link it to the failing Zephyr test.
        - Transition the story from `In Testing` → **`In Progress`**.
        - **Do NOT** promote failing tests into `automation_suite/`.

---

## Workflow B: Resolved Defect Re-Test Lifecycle

1. **Pick Up Resolved Defects**:
   - Query Jira/ADO for Defect tickets in **`Resolved`** (or `Fixed` / `Ready for Verification`) status.
   - Identify the linked parent story, failing Zephyr test key, and `specs/story_<ticket_id>.md` + `test_data/story_<ticket_id>.json`.

2. **Re-Test the Failing Scenario**:
   - Invoke **`qa-runner`** to re-execute the exact failing scenario(s) linked to the defect.
   - Update the **Zephyr Test Execution** status (`PASS` or `FAIL`) with fresh evidence.

3. **Transition Defect & Parent Story**:
   - **If Defect Re-Test PASSES**:
     - Transition the Defect from `Resolved` → **`Closed`** (or `Verified`).
     - Check all other defects attached to the parent story:
       - If **all** defects are now `Closed` and all story Zephyr tests are `PASS`, transition the parent story to **`Tested`** and promote the verified scenarios + test data into `automation_suite/` via `qa-exporter`.
   - **If Defect Re-Test FAILS**:
     - Transition the Defect from `Resolved` → **`Reopened`** (or `In Progress`) with fresh failure logs and screenshot.
     - Keep the parent story in **`In Progress`**.
