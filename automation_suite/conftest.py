"""Shared Playwright fixtures, auth session caching, failure artifacts, and common BDD steps."""

import json
import re
import sys
from pathlib import Path
import pytest
from pytest_bdd import given, when, then, parsers
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from automation_suite.config.settings import SETTINGS, load_test_data
from automation_suite.pages.base_page import BasePage
from automation_suite.pages.dashboard_page import DashboardPage
from automation_suite.pages.login_page import LoginPage
from automation_suite.utils.heal_context import (
    get_last_heal_context,
    reset_last_heal_context,
)

SUITE_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = SUITE_DIR / "reports" / "artifacts"
# Stored outside reports/ so CI artifact uploads never leak live session cookies.
AUTH_STATE_PATH = SUITE_DIR / ".cache" / ".auth_state.json"


def _safe_name(nodeid: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_.-]+", "_", nodeid).strip("_")


def _save_failure_artifacts(
    nodeid: str,
    scenario: str,
    pw_page: Page,
    context: BrowserContext,
    browser_logs: list[str],
) -> None:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    stem = _safe_name(nodeid)
    screenshot_path = ARTIFACTS_DIR / f"{stem}.png"
    trace_path = ARTIFACTS_DIR / f"{stem}_trace.zip"
    log_path = ARTIFACTS_DIR / f"{stem}_browser.log"
    meta_path = ARTIFACTS_DIR / f"{stem}_context.json"

    try:
        pw_page.screenshot(path=str(screenshot_path), full_page=True)
    except Exception:
        screenshot_path = Path("")
    try:
        context.tracing.stop(path=str(trace_path))
    except Exception:
        trace_path = Path("")
    try:
        log_path.write_text("\n".join(browser_logs) + "\n", encoding="utf-8")
    except Exception:
        log_path = Path("")

    meta_path.write_text(
        json.dumps(
            {
                "nodeid": nodeid,
                "scenario": scenario,
                "heal_context": get_last_heal_context(),
                "screenshot": str(screenshot_path) if screenshot_path else "",
                "trace": str(trace_path) if trace_path else "",
                "browser_log": str(log_path) if log_path else "",
            },
            indent=2,
        ),
        encoding="utf-8",
    )


def _attach_log_listeners(pw_page: Page) -> list[str]:
    logs: list[str] = []
    pw_page.on(
        "console",
        lambda msg: logs.append(f"[CONSOLE:{msg.type}] {msg.text}")
        if msg.type in ("error", "warning")
        else None,
    )
    pw_page.on("pageerror", lambda err: logs.append(f"[PAGEERROR] {err}"))
    pw_page.on(
        "response",
        lambda res: logs.append(f"[HTTP {res.status}] {res.url}")
        if res.status >= 400
        else None,
    )
    return logs


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


@pytest.fixture(scope="session")
def test_data() -> dict:
    return load_test_data()


@pytest.fixture(scope="session")
def playwright_instance() -> Playwright:
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(playwright_instance: Playwright) -> Browser:
    pw_browser = playwright_instance.chromium.launch(headless=SETTINGS.headless)
    yield pw_browser
    pw_browser.close()


@pytest.fixture(scope="session")
def auth_storage_state(browser: Browser) -> str:
    """Authenticate once per session and cache storage_state.json outside reports/."""
    reset_last_heal_context()
    AUTH_STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    context = browser.new_context()
    context.tracing.start(screenshots=True, snapshots=True, sources=False)
    pw_page = context.new_page()
    browser_logs = _attach_log_listeners(pw_page)
    try:
        login_page = LoginPage(pw_page)
        login_page.load()
        login_page.login()
        DashboardPage(pw_page).expect_loaded()
        context.storage_state(path=str(AUTH_STATE_PATH))
        context.tracing.stop()
    except Exception:
        _save_failure_artifacts(
            nodeid="session::auth_storage_state",
            scenario="auth_storage_state",
            pw_page=pw_page,
            context=context,
            browser_logs=browser_logs,
        )
        raise
    finally:
        context.close()
    return str(AUTH_STATE_PATH)


@pytest.fixture
def page(request: pytest.FixtureRequest, browser: Browser) -> Page:
    """Provide an isolated page per scenario with tracing and automatic failure artifact capture."""
    reset_last_heal_context()
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    use_auth = request.node.get_closest_marker("unauthenticated") is None
    storage = request.getfixturevalue("auth_storage_state") if use_auth else None

    context = browser.new_context(storage_state=storage)
    context.tracing.start(screenshots=True, snapshots=True, sources=False)
    pw_page = context.new_page()
    browser_logs = _attach_log_listeners(pw_page)

    yield pw_page

    failed = any(
        getattr(request.node, f"rep_{phase}", None) is not None
        and getattr(request.node, f"rep_{phase}").failed
        for phase in ("setup", "call", "teardown")
    )
    if failed:
        _save_failure_artifacts(
            nodeid=request.node.nodeid,
            scenario=request.node.name,
            pw_page=pw_page,
            context=context,
            browser_logs=browser_logs,
        )
    else:
        context.tracing.stop()

    context.close()


@given("the user is logged into OrangeHRM as Admin")
def given_logged_in_as_admin(page: Page) -> None:
    BasePage(page).open(SETTINGS.dashboard_url)
    DashboardPage(page).expect_loaded()


@when(parsers.parse('the user navigates to the "{module_name}" module'))
def when_navigate_module(page: Page, module_name: str) -> None:
    BasePage(page).navigate_sidebar(module_name)
    BasePage(page).expect_heading(module_name)


@then("the Dashboard heading should be visible")
def then_dashboard_heading_visible(page: Page) -> None:
    DashboardPage(page).expect_loaded()
