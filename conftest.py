
import os
from pathlib import Path

import pytest
from dotenv import load_dotenv
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page

from utils.openemr_api_client import OpenEMRApiClient

load_dotenv()


@pytest.fixture(scope="session")
def app_url():
    """Base URL for the OpenEMR demo application."""
    return os.getenv(
        "OPENEMR_BASE_URL",
        "https://demo.openemr.io/a/openemr",
    )


@pytest.fixture
def openemr_page(page: Page, app_url: str):
    """Open the OpenEMR application before each UI test."""
    page.goto(app_url)
    return page


@pytest.fixture(scope="session")
def demo_credentials() -> tuple[str, str]:
    """Return demo credentials configured through environment variables."""
    username = os.getenv("OPENEMR_USERNAME")
    password = os.getenv("OPENEMR_PASSWORD")

    if not username or not password:
        missing = [
            name
            for name, value in (
                ("OPENEMR_USERNAME", username),
                ("OPENEMR_PASSWORD", password),
            )
            if not value
        ]
        pytest.skip(
            "Authenticated UI test requires "
            + " and ".join(missing)
            + " in the environment or a local .env file."
        )

    return username, password


@pytest.fixture
def fhir_api_client(app_url: str):
    """Create an API client using an optional OAuth bearer token."""
    client = OpenEMRApiClient(
        app_url,
        bearer_token=os.getenv("OPENEMR_API_TOKEN"),
    )
    yield client
    client.close()


@pytest.fixture
def unauthenticated_fhir_api_client(app_url: str):
    """Create an API client without credentials for authorization tests."""
    client = OpenEMRApiClient(app_url)
    yield client
    client.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture a screenshot automatically when a UI test fails."""

    outcome = yield
    report = outcome.get_result()

    if report.failed:
        page = item.funcargs.get("page")

        if page and not page.is_closed():
            try:
                screenshot_dir = Path("screenshots")
                screenshot_dir.mkdir(exist_ok=True)

                safe_name = "".join(
                    c if c.isalnum() or c in "-_" else "_"
                    for c in item.nodeid
                )
                screenshot_path = screenshot_dir / f"{safe_name}.png"

                page.screenshot(
                    path=str(screenshot_path),
                    full_page=True,
                    mask=[
                        page.locator("iframe"),
                        page.locator("input"),
                        page.locator("textarea"),
                        page.locator("select"),
                        page.get_by_role("table"),
                        page.get_by_role("grid"),
                        page.get_by_role("dialog"),
                    ],
                )
                print(f"\nFailure screenshot saved: {screenshot_path}")
            except (OSError, PlaywrightError) as error:
                print(
                    "\nScreenshot capture failed "
                    f"({type(error).__name__})."
                )
