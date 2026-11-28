# QA Run Summary — OrangeHRM

- **Target URL**: `https://opensource-demo.orangehrmlive.com/web/index.php/auth/login`
- **Date**: 2026-11-28

## Results

| Target | Mode | Status | Details |
| :--- | :--- | :--- | :--- |
| [tests/deterministic/test_orangehrm_login.py](../tests/deterministic/test_orangehrm_login.py) | Deterministic (`unittest` + `playwright`) | **PASSED** (`2/2` in `20.403s`) | `test_valid_login_and_logout` and `test_invalid_login_shows_error` passed |
| [specs/orangehrm_login.md](../specs/orangehrm_login.md) | Agentic (`qa-runner` + Playwright MCP) | **READY** | Requires Node.js + `@playwright/mcp` registered in MCP config to run via `qa-runner` |
| [specs/orangehrm_login_regression.md](../specs/orangehrm_login_regression.md) | Regression Spec (`deterministic: true`) | **READY** | Linked to `tests/deterministic/test_orangehrm_login.py` |
