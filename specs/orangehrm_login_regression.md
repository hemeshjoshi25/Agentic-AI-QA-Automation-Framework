---
id: orangehrm-login-regression
url: https://opensource-demo.orangehrmlive.com/web/index.php/auth/login
parallel: false
deterministic: true
output_script: tests/deterministic/test_orangehrm_login.py
max_steps: 15
tags: [regression, critical, auth, orangehrm]
---

# OrangeHRM Critical Login Regression (Deterministic Export Enabled)

## Scenario: Login and logout cleanly
- Navigate to `https://opensource-demo.orangehrmlive.com/web/index.php/auth/login`.
- Fill `Username` with `Admin` and `Password` with `admin123`.
- Click `Login` and verify the `Dashboard` heading is visible.
- Open the user profile dropdown in the top-right header and click `Logout`.
- Verify the login form (`Login` button) is visible again.
