"""Step definitions for automation_suite/features/pim.feature."""

from pytest_bdd import scenarios, when, then, parsers
from playwright.sync_api import Page
from automation_suite.pages.pim_page import PimPage

scenarios("../features/pim.feature")


@when(parsers.parse('searches employees by hint "{hint}"'))
def when_search_employee(page: Page, hint: str) -> None:
    PimPage(page).search_employee_by_name(hint)


@when("opens the Add Employee form")
def when_open_add_employee(page: Page) -> None:
    PimPage(page).open_add_employee_form()


@then("the Add Employee First Name and Last Name fields should be visible")
def then_add_employee_fields_visible(page: Page) -> None:
    PimPage(page).expect_add_employee_fields_visible()
