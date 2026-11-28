"""Page Object for OrangeHRM Admin (User Management) module."""

from automation_suite.locators.common_locators import CommonLocators
from automation_suite.locators.orangehrm_locators import AdminLocators
from automation_suite.pages.base_page import BasePage
from automation_suite.utils.heal_context import heal_context


@heal_context(
    intent="Manage and search system users in the Admin module",
    module="admin",
    locator_class="AdminLocators",
)
class AdminPage(BasePage):
    @heal_context(intent="Navigate to Admin module via sidebar", module="admin")
    def open_module(self) -> None:
        self.navigate_sidebar("Admin")
        self.expect_heading("Admin")

    @heal_context(
        intent="Filter system users by username and submit Search",
        module="admin",
        locator_class="AdminLocators.USERNAME_FILTER_GROUP",
    )
    def search_user(self, username: str) -> None:
        self.resolve(AdminLocators.USERNAME_FILTER_GROUP).locator("input").fill(username)
        self.click_button("Search", intent="Submit Admin system user search")

    @heal_context(intent="Verify expected username appears in results table", module="admin")
    def expect_user_in_results(self, username: str) -> None:
        self.expect_visible(CommonLocators.CELL_BY_NAME, cell_text=username)

    @heal_context(intent="Click Add and verify Add User form opens", module="admin")
    def open_add_user_form(self) -> None:
        self.click_button("Add", intent="Open Add User form in Admin")
        self.expect_heading("Add User")
