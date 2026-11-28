---
id: orangehrm-leave
url: https://opensource-demo.orangehrmlive.com/web/index.php/auth/login
parallel: true
deterministic: true
output_script: automation_suite/tests/test_leave.py
max_steps: 20
tags: [regression, leave, orangehrm]
---

# OrangeHRM Leave Management

## Scenario: Verify Leave List controls
- Log in with valid Admin credentials and navigate to `Leave`.
- Verify the `Leave` heading and `Search` / `Reset` action buttons are visible.
