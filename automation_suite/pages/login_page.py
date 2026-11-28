"""Page Object for OrangeHRM Login and Logout."""

from automation_suite.config.settings import SETTINGS
from automation_suite.locators.common_locators import CommonLocators
from automation_suite.pages.base_page import BasePage
from automation_suite.utils.heal_context import heal_context


@heal_context(
    intent="Authenticate and sign out of OrangeHRM",
    module="auth",
    locator_class="CommonLocators",
    expected_state="User lands on Dashboard on valid login or sees Invalid credentials alert",
)
class LoginPage(BasePage):
    @heal_context(intent="Open OrangeHRM login page and verify Login button is ready", module="auth")
    def load(self) -> None:
        self.open(SETTINGS.base_url)
        self.expect_visible(CommonLocators.BUTTON_BY_NAME, button_name="Login")

    @heal_context(intent="Submit username and password on the login form", module="auth")
    def login(self, username: str = SETTINGS.username, password: str = SETTINGS.password) -> None:
        self.fill_placeholder("Username", username, intent="Enter OrangeHRM login username")
        self.fill_placeholder("Password", password, intent="Enter OrangeHRM login password")
        self.click_button("Login", intent="Submit OrangeHRM login credentials")

    @heal_context(intent="Verify invalid credentials alert banner appears", module="auth")
    def expect_invalid_credentials_error(self) -> None:
        self.expect_visible(CommonLocators.TEXT_BY_VALUE, text="Invalid credentials")

    @heal_context(intent="Verify a specific login error message is shown", module="auth")
    def expect_error_message(self, message: str) -> None:
        self.expect_visible(CommonLocators.TEXT_BY_VALUE, text=message)

    @heal_context(
        intent="Verify login form is displayed (user is logged out)",
        module="auth",
        locator_class="CommonLocators.BUTTON_BY_NAME",
    )
    def expect_login_form_visible(self) -> None:
        self.expect_visible(CommonLocators.BUTTON_BY_NAME, button_name="Login")

    @heal_context(
        intent="Open profile dropdown and log out",
        module="auth",
        expected_state="Login button is visible again",
    )
    def logout(self) -> None:
        self.click(CommonLocators.USER_DROPDOWN)
        self.click(CommonLocators.MENUITEM_BY_NAME, item_name="Logout")
        self.expect_login_form_visible()
