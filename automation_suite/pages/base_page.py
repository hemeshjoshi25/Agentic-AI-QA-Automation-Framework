"""Reusable BasePage / common methods layer resolving parameterized LocatorSpec templates."""

from pathlib import Path
from playwright.sync_api import Locator, Page, expect
from automation_suite.config.settings import SETTINGS
from automation_suite.locators.common_locators import CommonLocators, LocatorSpec
from automation_suite.utils.heal_context import heal_context, record_locator_intent


@heal_context(
    intent="Provide reusable browser interactions, template locator resolution, and assertions",
    module="common",
    locator_class="CommonLocators",
)
class BasePage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.timeout = SETTINGS.timeout_ms

    def resolve(self, spec: LocatorSpec, intent: str | None = None, **params: str) -> Locator:
        """Resolve a (optionally parameterized) LocatorSpec into a Playwright Locator."""
        resolved = spec.format(intent=intent, **params) if (params or intent) else spec
        record_locator_intent(resolved.strategy, resolved.value, resolved.name, resolved.intent)
        if resolved.strategy == "role":
            return self.page.get_by_role(resolved.value, name=resolved.name)  # type: ignore[arg-type]
        if resolved.strategy == "placeholder":
            return self.page.get_by_placeholder(resolved.value)
        if resolved.strategy == "text":
            return self.page.get_by_text(resolved.value)
        if resolved.strategy == "css":
            if resolved.name:
                return self.page.locator(resolved.value, has_text=resolved.name)
            return self.page.locator(resolved.value)
        raise ValueError(f"Unsupported locator strategy: {resolved.strategy}")

    @heal_context(intent="Navigate to target URL", module="common")
    def open(self, url: str) -> None:
        self.page.goto(url, wait_until="domcontentloaded", timeout=self.timeout)

    @heal_context(intent="Click a LocatorSpec target", module="common")
    def click(self, spec: LocatorSpec, intent: str | None = None, **params: str) -> None:
        self.resolve(spec, intent=intent, **params).first.click(timeout=self.timeout)

    @heal_context(intent="Fill an input identified by LocatorSpec", module="common")
    def fill(self, spec: LocatorSpec, value: str, intent: str | None = None, **params: str) -> None:
        self.resolve(spec, intent=intent, **params).first.fill(value, timeout=self.timeout)

    @heal_context(intent="Verify a LocatorSpec element is visible", module="common")
    def expect_visible(self, spec: LocatorSpec, intent: str | None = None, **params: str) -> None:
        expect(self.resolve(spec, intent=intent, **params).first).to_be_visible(timeout=self.timeout)

    @heal_context(intent="Click a button by visible name", module="common", locator_class="CommonLocators.BUTTON_BY_NAME")
    def click_button(self, button_name: str, intent: str | None = None) -> None:
        self.click(CommonLocators.BUTTON_BY_NAME, intent=intent, button_name=button_name)

    @heal_context(intent="Fill an input by placeholder text", module="common", locator_class="CommonLocators.INPUT_BY_PLACEHOLDER")
    def fill_placeholder(self, placeholder: str, value: str, intent: str | None = None) -> None:
        self.fill(CommonLocators.INPUT_BY_PLACEHOLDER, value, intent=intent, placeholder=placeholder)

    @heal_context(intent="Navigate to a sidebar module by link name", module="navigation", locator_class="CommonLocators.LINK_BY_NAME")
    def navigate_sidebar(self, module_name: str) -> None:
        self.click(CommonLocators.LINK_BY_NAME, link_name=module_name)

    @heal_context(intent="Verify page heading is visible", module="navigation", locator_class="CommonLocators.HEADING_BY_NAME")
    def expect_heading(self, text: str) -> None:
        self.expect_visible(CommonLocators.HEADING_BY_NAME, heading=text)

    def capture_screenshot(self, path: Path) -> str:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.page.screenshot(path=str(path), full_page=True)
        return str(path)
