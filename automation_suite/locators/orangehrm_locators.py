"""Module-specific structural locators that cannot be expressed as simple <<param>> templates."""

from automation_suite.locators.common_locators import LocatorSpec


class DashboardLocators:
    SIDEBAR_MODULES = ("Admin", "PIM", "Leave", "Time", "Recruitment", "My Info")
    WIDGET_CARD = LocatorSpec("css", ".orangehrm-dashboard-widget", intent="Dashboard widget card")


class AdminLocators:
    USERNAME_FILTER_INPUT = LocatorSpec(
        "css",
        ".oxd-input-group:has-text('Username') input",
        intent="Admin username filter text input",
    )
