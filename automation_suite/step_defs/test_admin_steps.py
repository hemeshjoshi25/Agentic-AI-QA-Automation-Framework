"""Step definitions for automation_suite/features/admin.feature."""

from pytest_bdd import scenarios, when, then, parsers
from playwright.sync_api import Page
from automation_suite.pages.admin_page import AdminPage

scenarios("../features/admin.feature")


@when(parsers.parse('searches for system user "{username}"'))
def when_search_user(page: Page, username: str) -> None:
    AdminPage(page).search_user(username)


@then(parsers.parse('"{username}" should appear in the user results'))
def then_user_in_results(page: Page, username: str) -> None:
    AdminPage(page).expect_user_in_results(username)


@when("the user opens the Add User form")
def when_open_add_user(page: Page) -> None:
    AdminPage(page).open_add_user_form()


@then(parsers.parse('the "{heading}" heading should be visible'))
def then_heading_visible(page: Page, heading: str) -> None:
    AdminPage(page).expect_heading(heading)
