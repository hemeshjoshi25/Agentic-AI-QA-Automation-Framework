"""Central configuration, multi-environment/role profiles, and test data loader."""

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TEST_DATA_DIR = Path(__file__).resolve().parent.parent / "test_data"

# Load .env from the project root BEFORE Settings defaults are evaluated.
# Real environment variables (e.g. CI secrets) take precedence over .env values.
load_dotenv(PROJECT_ROOT / ".env", override=False)


@dataclass(frozen=True)
class Settings:
    target_env: str = os.getenv("TARGET_ENV", "qa")
    base_url: str = os.getenv(
        "BASE_URL",
        "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login",
    )
    username: str = os.getenv("ORANGEHRM_USER", "Admin")
    password: str = os.getenv("ORANGEHRM_PASS", "admin123")
    ess_user: str = os.getenv("ESS_USER", "")
    ess_pass: str = os.getenv("ESS_PASS", "")
    manager_user: str = os.getenv("MANAGER_USER", "")
    manager_pass: str = os.getenv("MANAGER_PASS", "")
    headless: bool = os.getenv("HEADLESS", "true").lower() == "true"
    timeout_ms: int = int(os.getenv("TIMEOUT_MS", "15000"))

    @property
    def dashboard_url(self) -> str:
        """Resolve OrangeHRM dashboard URL safely from base_url."""
        if "/auth/login" in self.base_url:
            return self.base_url.replace("/auth/login", "/dashboard/index")
        return urljoin(self.base_url.rstrip("/") + "/", "web/index.php/dashboard/index")

    def credentials_for(self, role: str = "admin") -> tuple[str, str]:
        """Return (username, password) for a given role profile."""
        key = role.lower()
        if key == "ess" and self.ess_user:
            return self.ess_user, self.ess_pass
        if key == "manager" and self.manager_user:
            return self.manager_user, self.manager_pass
        return self.username, self.password


SETTINGS = Settings()


def load_test_data(module: str | None = None, filename: str = "orangehrm_data.json") -> dict[str, Any]:
    """Load centralized JSON test data for a module or the full suite."""
    data_path = TEST_DATA_DIR / filename
    data = json.loads(data_path.read_text(encoding="utf-8"))
    if module is not None:
        return data.get(module, {})
    return data
