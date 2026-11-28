"""Page Object for OrangeHRM Dashboard and main navigation."""

from typing import Iterable
from automation_suite.locators.common_locators import CommonLocators
from automation_suite.locators.orangehrm_locators import DashboardLocators
from automation_suite.pages.base_page import BasePage
from automation_suite.utils.heal_context import heal_context


@heal_context(
    intent="Verify Dashboard widgets and primary sidebar navigation",
    module="dashboard",
    locator_class="DashboardLocators",
)
class DashboardPage(BasePage):
    @heal_context(intent="Verify Dashboard heading is visible", module="dashboard")
    def expect_loaded(self) -> None:
        self.expect_heading("Dashboard")

    @heal_context(
        intent="Verify primary sidebar module links are visible",
        module="dashboard",
        locator_class="DashboardLocators.SIDEBAR_MODULES",
    )
    def expect_sidebar_modules_visible(
        self, modules: Iterable[str] = DashboardLocators.SIDEBAR_MODULES
    ) -> None:
        for module in modules:
            self.expect_visible(CommonLocators.LINK_BY_NAME, link_name=module)

    @heal_context(
        intent="Verify at least one Dashboard widget card is rendered",
        module="dashboard",
        locator_class="DashboardLocators.WIDGET_CARD",
    )
    def expect_widgets_visible(self) -> None:
        self.expect_visible(DashboardLocators.WIDGET_CARD)
