---
id: orangehrm-admin
url: https://opensource-demo.orangehrmlive.com/web/index.php/auth/login
parallel: true
deterministic: true
output_script: automation_suite/tests/test_admin.py
max_steps: 20
tags: [regression, admin, orangehrm]
---

# OrangeHRM Admin User Management

## Scenario: Search system users and open Add User form
- Log in with valid Admin credentials and navigate to `Admin`.
- Search for username `Admin` and verify `Admin` appears in the results table.
- Click `Add` and verify the `Add User` heading is visible.
