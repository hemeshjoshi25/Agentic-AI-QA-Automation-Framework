---
id: todomvc-critical-regression
url: https://demo.playwright.dev/todomvc
parallel: true
deterministic: true
output_script: tests/deterministic/test_todomvc_regression.py
max_steps: 15
tags: [regression, critical]
---

# TodoMVC Critical Regression (Deterministic Export Enabled)

## Scenario: Create, edit, and delete a todo
- Navigate to the TodoMVC application.
- Add a new todo item `"Deploy QA framework"`.
- Verify `"Deploy QA framework"` is visible in the list.
- Delete `"Deploy QA framework"` using its destroy/remove button.
- Verify the todo list is empty and `"Deploy QA framework"` is no longer visible.
