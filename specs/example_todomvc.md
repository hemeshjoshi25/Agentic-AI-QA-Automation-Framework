---
id: todomvc-exploratory
url: https://demo.playwright.dev/todomvc
parallel: true
deterministic: false
max_steps: 20
tags: [smoke, todomvc]
---

# TodoMVC Core User Flows

## Scenario 1: Add and complete a todo item
- Navigate to the TodoMVC application.
- Add a new todo item titled `"Write Playwright MCP tests"`.
- Verify `"Write Playwright MCP tests"` appears in the todo list and the remaining count shows `1 item left`.
- Mark `"Write Playwright MCP tests"` as completed.
- Verify the item is shown as completed and the remaining count updates to `0 items left`.

## Scenario 2: Filter active and completed todos
- Ensure there is at least one active todo (`"Review PR"`) and one completed todo (`"Write Playwright MCP tests"`).
- Click the `Active` filter and verify only `"Review PR"` is visible.
- Click the `Completed` filter and verify only `"Write Playwright MCP tests"` is visible.
- Click `All` and verify both items are visible.
