"""Step definitions for automation_suite/features/auth.feature."""

from pytest_bdd import scenarios, given, when, then, parsers
from playwright.sync_api import Page, expect
from automation_suite.pages.login_page import LoginPage

scenarios("../features/auth.feature")


@given("the user is on the OrangeHRM login page")
def given_on_login_page(page: Page) -> None:
    LoginPage(page).load()


@when("the user logs in with valid Admin credentials")
def when_login_valid(page: Page) -> None:
    LoginPage(page).login()


@when(parsers.parse('the user logs in with username "{username}" and password "{password}"'))
def when_login_with_creds(page: Page, username: str, password: str) -> None:
    LoginPage(page).login(username=username, password=password)


@when("the user logs out from the profile menu")
def when_logout(page: Page) -> None:
    LoginPage(page).logout()


@then("the Login button should be visible")
def then_login_button_visible(page: Page) -> None:
    expect(page.get_by_role("button", name="Login")).to_be_visible()


@then(parsers.parse('an "{message}" error message should be visible'))
def then_error_message_visible(page: Page, message: str) -> None:
    expect(page.get_by_text(message)).to_be_visible()
