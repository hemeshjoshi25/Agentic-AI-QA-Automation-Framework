"""Shared parameterized UI locators reused across all pages."""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class LocatorSpec:
    """Semantic locator template with <<param>> substitution and healing intent."""

    strategy: str  # role | placeholder | text | css
    value: str
    name: str = ""
    intent: str = ""

    def format(self, intent: str | None = None, **params: str) -> "LocatorSpec":
        """Replace <<key>> placeholders in value, name, and intent."""
        val, nm, it = self.value, self.name, self.intent
        for key, replacement in params.items():
            token = f"<<{key}>>"
            val = val.replace(token, replacement)
            nm = nm.replace(token, replacement)
            it = it.replace(token, replacement)
        return replace(self, value=val, name=nm, intent=intent or it)


class CommonLocators:
    # Reusable parameterized templates
    BUTTON_BY_NAME = LocatorSpec("role", "button", name="<<button_name>>", intent="Button labeled '<<button_name>>'")
    INPUT_BY_PLACEHOLDER = LocatorSpec("placeholder", "<<placeholder>>", intent="Input with placeholder '<<placeholder>>'")
    TEXT_BY_VALUE = LocatorSpec("text", "<<text>>", intent="Visible text '<<text>>'")
    MENUITEM_BY_NAME = LocatorSpec("role", "menuitem", name="<<item_name>>", intent="Menu item '<<item_name>>'")
    HEADING_BY_NAME = LocatorSpec("role", "heading", name="<<heading>>", intent="Heading '<<heading>>'")
    LINK_BY_NAME = LocatorSpec("role", "link", name="<<link_name>>", intent="Navigation link '<<link_name>>'")
    CELL_BY_NAME = LocatorSpec("role", "cell", name="<<cell_text>>", intent="Table cell '<<cell_text>>'")

    # Shared structural locators
    USER_DROPDOWN = LocatorSpec("css", ".oxd-userdropdown-tab", intent="Top-right user profile dropdown")
