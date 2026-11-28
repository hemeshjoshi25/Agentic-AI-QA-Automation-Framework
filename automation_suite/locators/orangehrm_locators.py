"""Module-specific structural locators that cannot be expressed as simple <<param>> templates."""

from automation_suite.locators.common_locators import LocatorSpec


class DashboardLocators:
    SIDEBAR_MODULES = ("Admin", "PIM", "Leave", "Time", "Recruitment", "My Info")
    WIDGET_CARD = LocatorSpec("css", ".orangehrm-dashboard-widget", intent="Dashboard widget card")


class AdminLocators:
    USERNAME_FILTER_GROUP = LocatorSpec(
        "css",
        ".oxd-input-group",
        name="Username",
        intent="Admin username filter input group",
    )
