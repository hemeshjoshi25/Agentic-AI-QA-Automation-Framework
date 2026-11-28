---
id: orangehrm-login-exploratory
url: https://opensource-demo.orangehrmlive.com/web/index.php/auth/login
parallel: true
deterministic: false
max_steps: 20
tags: [smoke, auth, orangehrm]
---

# OrangeHRM Authentication & Dashboard Flows

## Scenario 1: Valid login to Dashboard
- Navigate to `https://opensource-demo.orangehrmlive.com/web/index.php/auth/login`.
- Enter `Admin` in the `Username` field and `admin123` in the `Password` field.
- Click the `Login` button.
- Verify the URL navigates to `/dashboard/index` and the `Dashboard` heading is visible.

## Scenario 2: Invalid password shows error alert
- Navigate to `https://opensource-demo.orangehrmlive.com/web/index.php/auth/login`.
- Enter `Admin` in the `Username` field and `wrongpass` in the `Password` field.
- Click the `Login` button.
- Verify an error alert containing `Invalid credentials` is visible and the user remains on the login page.
