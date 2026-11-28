"""Step definitions for automation_suite/features/leave.feature."""

from pytest_bdd import scenarios, then
from playwright.sync_api import Page
from automation_suite.pages.leave_page import LeavePage

scenarios("../features/leave.feature")


@then("the Leave Search and Reset buttons should be visible")
def then_leave_controls_visible(page: Page) -> None:
    LeavePage(page).expect_leave_list_controls_visible()
