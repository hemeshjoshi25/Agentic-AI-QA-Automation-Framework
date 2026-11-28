"""Page Object for OrangeHRM PIM (Employee Management) module."""

from automation_suite.locators.common_locators import CommonLocators
from automation_suite.pages.base_page import BasePage
from automation_suite.utils.heal_context import heal_context


@heal_context(
    intent="Search employees and open Add Employee form in PIM",
    module="pim",
    locator_class="CommonLocators",
)
class PimPage(BasePage):
    @heal_context(intent="Navigate to PIM module via sidebar", module="pim")
    def open_module(self) -> None:
        self.navigate_sidebar("PIM")
        self.expect_heading("PIM")

    @heal_context(intent="Search employees using employee name hint input", module="pim")
    def search_employee_by_name(self, name: str) -> None:
        self.fill_placeholder("Type for hints...", name, intent="Enter employee name hint in PIM")
        self.click_button("Search", intent="Submit PIM employee search")

    @heal_context(intent="Click Add and verify Add Employee form opens", module="pim")
    def open_add_employee_form(self) -> None:
        self.click_button("Add", intent="Open Add Employee form in PIM")
        self.expect_heading("Add Employee")

    @heal_context(intent="Verify First Name and Last Name inputs are visible on Add Employee form", module="pim")
    def expect_add_employee_fields_visible(self) -> None:
        self.expect_visible(CommonLocators.INPUT_BY_PLACEHOLDER, placeholder="First Name")
        self.expect_visible(CommonLocators.INPUT_BY_PLACEHOLDER, placeholder="Last Name")
