"""Step definitions for automation_suite/features/dashboard.feature."""

from pytest_bdd import scenarios, then
from playwright.sync_api import Page
from automation_suite.pages.dashboard_page import DashboardPage

scenarios("../features/dashboard.feature")


@then("at least one dashboard widget should be visible")
def then_widgets_visible(page: Page) -> None:
    DashboardPage(page).expect_widgets_visible()


@then("all primary sidebar modules should be visible")
def then_sidebar_modules_visible(page: Page, test_data: dict) -> None:
    expected = test_data.get("dashboard", {}).get("expected_modules")
    if expected:
        DashboardPage(page).expect_sidebar_modules_visible(modules=expected)
    else:
        DashboardPage(page).expect_sidebar_modules_visible()
