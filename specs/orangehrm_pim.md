---
id: orangehrm-pim
url: https://opensource-demo.orangehrmlive.com/web/index.php/auth/login
parallel: true
deterministic: true
output_script: automation_suite/tests/test_pim.py
max_steps: 20
tags: [regression, pim, orangehrm]
---

# OrangeHRM PIM Employee Management

## Scenario: Search employees and open Add Employee form
- Log in with valid Admin credentials and navigate to `PIM`.
- Search employees using the hint input and click `Search`.
- Click `Add` and verify `Add Employee` with `First Name` and `Last Name` fields is visible.
