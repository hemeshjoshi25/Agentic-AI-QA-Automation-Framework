"""Page Object for OrangeHRM Leave module."""

from automation_suite.locators.common_locators import CommonLocators
from automation_suite.pages.base_page import BasePage
from automation_suite.utils.heal_context import heal_context


@heal_context(
    intent="Navigate to Leave module and verify Leave List controls",
    module="leave",
    locator_class="CommonLocators",
)
class LeavePage(BasePage):
    @heal_context(intent="Navigate to Leave module via sidebar", module="leave")
    def open_module(self) -> None:
        self.navigate_sidebar("Leave")
        self.expect_heading("Leave")

    @heal_context(intent="Verify Search and Reset buttons are visible on Leave List", module="leave")
    def expect_leave_list_controls_visible(self) -> None:
        self.expect_visible(CommonLocators.BUTTON_BY_NAME, button_name="Search")
        self.expect_visible(CommonLocators.BUTTON_BY_NAME, button_name="Reset")
