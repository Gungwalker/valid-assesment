"""
Shared fixtures and configuration for the Pre-Viz Engine test suite.
"""

import os
import pytest
from datetime import datetime
from playwright.sync_api import Page, BrowserContext

BASE_URL = "https://previz-engine-m1mm9ayva-valid.vercel.app"

# Directory where failure screenshots are saved
SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "reports", "screenshots")


@pytest.fixture(scope="session")
def base_url(pytestconfig) -> str:
    return pytestconfig.getoption("base_url") or BASE_URL


# ---------------------------------------------------------------------------
# Screenshot on failure hook
# ---------------------------------------------------------------------------


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture a screenshot whenever a test fails."""
    outcome = yield
    rep = outcome.get_result()

    if rep.when == "call" and rep.failed:
        # Try to get the page fixture from the test
        page: Page | None = None
        for fixture_name in ("page", "mobile_page"):
            page = item.funcargs.get(fixture_name)
            if page is not None:
                break

        if page is not None:
            os.makedirs(SCREENSHOT_DIR, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            test_name = (
                item.nodeid.replace("/", "_").replace("::", "_").replace(" ", "_")
            )
            screenshot_path = os.path.join(
                SCREENSHOT_DIR, f"FAIL_{test_name}_{timestamp}.png"
            )
            try:
                page.screenshot(path=screenshot_path, full_page=True)
                rep.longrepr = f"{rep.longrepr}\n\nScreenshot saved: {screenshot_path}"
            except Exception as exc:
                rep.longrepr = f"{rep.longrepr}\n\n(Screenshot capture failed: {exc})"


# ---------------------------------------------------------------------------
# Browser context — desktop (default)
# ---------------------------------------------------------------------------


@pytest.fixture
def page(browser, base_url) -> Page:
    """Standard desktop page (1280×800)."""
    context: BrowserContext = browser.new_context(
        viewport={"width": 1280, "height": 800},
        locale="en-US",
    )
    page = context.new_page()
    yield page
    context.close()


# ---------------------------------------------------------------------------
# Browser context — mobile (375×812, iPhone-like)
# ---------------------------------------------------------------------------


@pytest.fixture
def mobile_page(browser, base_url) -> Page:
    """Mobile viewport page (375×812)."""
    context: BrowserContext = browser.new_context(
        viewport={"width": 375, "height": 812},
        user_agent=(
            "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) "
            "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 "
            "Mobile/15E148 Safari/604.1"
        ),
        locale="en-US",
    )
    page = context.new_page()
    yield page
    context.close()


# ---------------------------------------------------------------------------
# Helpers exposed to tests
# ---------------------------------------------------------------------------


@pytest.fixture
def studio_url(base_url) -> str:
    return base_url + "/"


@pytest.fixture
def history_url(base_url) -> str:
    return base_url + "/history"


@pytest.fixture
def stock_footage_url(base_url) -> str:
    return base_url + "/stock-footage"
