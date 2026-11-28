# Nightly Regression & Maintenance Hardening Backlog

Concrete QA architecture decisions and future hardening items for running `automation_suite/` as an unattended **daily/nightly regression suite** alongside **Jira / ADO + Zephyr** story testing.

---

## 1. Zephyr vs. `automation_suite/features/*.feature` (Keep vs. Drop)

| Artifact | Keep? | Role & Maintenance Rule |
| :--- | :--- | :--- |
| **`automation_suite/features/*.feature`** | **YES (Git Source of Truth)** | Executable deterministic regression code. Runs in PR and nightly CI with **zero runtime dependency on Zephyr's API** (a Zephyr outage must never block nightly regression). |
| **Zephyr Test Cases** | **YES (Audit & Release Ledger)** | Tracks story traceability, test cycles, pass/fail history, and release sign-off. Link automated `.feature` scenarios via `@zephyr_<key>` tags and push `junit.xml` results back to Zephyr in a CI post-step (`if: always()`). |
| **`guides/story_<id>.md` & `test_data/story_<id>.json`** | **DELETE after promotion** | Staging files only while a story is `In Testing` / `In Progress`. Once promoted into `automation_suite/`, delete them to avoid triple maintenance (`Zephyr` + `guides/` + `.feature`). |
| **Exploratory / One-Off Edge Checks** | **Do NOT promote** | Keep `deterministic: false` so nightly runs stay fast, focused, and low-flake. |

---

## 2. Planned Hardening Items (Not Yet Implemented)

### 1. Nightly CI Cron & Concurrency Guard
- **Where**: `.github/workflows/qa-regression.yml`
- **Action**:
  - Add `schedule: - cron: "0 2 * * *"` (daily 2 AM UTC) for full `--suite all` nightly runs.
  - Add `concurrency: group: qa-${{ github.ref }}` with `cancel-in-progress: true` on PRs (and `false` on nightly/main) to avoid overlapping runs.

### 2. Automatic Flake Retry & Separate Navigation Timeout
- **Where**: `requirements.txt`, `automation_suite/pytest.ini`, `automation_suite/config/settings.py`, `automation_suite/pages/base_page.py`
- **Action**:
  - Add `pytest-rerunfailures` (`--reruns 1 --reruns-delay 2`) so transient 1–2s network hiccups self-recover *before* writing `heal_trigger.json` or firing notifications.
  - Split `TIMEOUT_MS=15000` (element assertions/actions) from `NAV_TIMEOUT_MS=30000` (`Page.goto` initial page loads).

### 3. Open-PR Deduplication for `qa-healer`
- **Where**: `.agent/ORCHESTRATOR.md`
- **Action**:
  - Before creating a new `qa-bot/heal-*` worktree/PR, run `gh pr list --state open --search "head:qa-bot/heal-"` so repeated nightly failures over a weekend do not open duplicate healing PRs.

### 4. Mid-Run Auth Session Expiry Recovery
- **Where**: `automation_suite/conftest.py`
- **Action**:
  - In `given_logged_in_as_admin`, if navigating to `SETTINGS.dashboard_url` redirects to `/auth/login` (session cookie expired during a long nightly suite), re-authenticate once and refresh `automation_suite/.cache/.auth_state.json` instead of failing all remaining scenarios.

### 5. Post-Promotion Cleanup & Mutating Test Data Uniqueness
- **Where**: `.agent/skills/qa-story-workflow/SKILL.md`, `.agent/skills/qa-exporter/SKILL.md`
- **Action**:
  - Delete `guides/story_<ticket_id>.md` and `test_data/story_<ticket_id>.json` once promoted to `automation_suite/`.
  - Require unique run suffixes (UUID/timestamp) + teardown cleanup for any promoted test that creates records (e.g., Add Employee, Add User, Apply Leave) so nightly runs never collide on duplicate data.

### 6. Zephyr Traceability Tagging (`@zephyr_*`) & Non-Blocking Result Sync
- **Where**: `automation_suite/pytest.ini`, `.agent/skills/qa-exporter/SKILL.md`, `.github/workflows/qa-regression.yml`
- **Action**:
  - Tag exported `.feature` scenarios with their Zephyr test case key and upload `automation_suite/reports/junit.xml` to Zephyr in a non-blocking CI post-step (`continue-on-error: true`).
