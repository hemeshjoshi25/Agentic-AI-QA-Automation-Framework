---
id: story-000-example
url: https://opensource-demo.orangehrmlive.com/web/index.php/auth/login
parallel: true
deterministic: false
test_data: test_data/story_template.json
max_steps: 20
tags: [smoke, positive, ui]
---

# Story / Exploratory Guide Template

> Staging guide for active stories (`guides/story_<ticket_id>.md`) and exploratory checks executed by `qa-runner` via Playwright MCP. Once a story passes, `qa-exporter` promotes stable scenarios into `automation_suite/features/*.feature`.

## Scenario 1: Happy path
- Navigate to the target URL and authenticate using the configured role.
- Perform the primary user flow using values from `test_data/`.
- Verify the expected observable outcome on screen.

## Scenario 2: Negative / validation case
- Submit invalid or missing input.
- Verify the expected error message is visible and no invalid state is persisted.
