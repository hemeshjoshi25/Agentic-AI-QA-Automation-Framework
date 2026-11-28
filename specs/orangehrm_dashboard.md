---
id: orangehrm-dashboard
url: https://opensource-demo.orangehrmlive.com/web/index.php/auth/login
parallel: true
deterministic: true
output_script: automation_suite/tests/test_dashboard.py
max_steps: 20
tags: [smoke, dashboard, orangehrm]
---

# OrangeHRM Dashboard & Navigation

## Scenario: Verify Dashboard widgets and sidebar modules after login
- Log in with valid Admin credentials.
- Verify the `Dashboard` heading and at least one dashboard widget are visible.
- Verify primary sidebar modules (`Admin`, `PIM`, `Leave`, `Time`, `Recruitment`, `My Info`) are visible.
