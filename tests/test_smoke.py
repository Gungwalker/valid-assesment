"""
Smoke tests — verify that all three pages load and expose their core elements.
Run these on every deploy before anything else.
"""
import pytest
from playwright.sync_api import Page, expect


BASE_URL = "https://previz-engine-m1mm9ayva-valid.vercel.app"


# ---------------------------------------------------------------------------
# Studio
# ---------------------------------------------------------------------------

@pytest.mark.smoke
def test_studio_page_loads(page: Page, studio_url: str):
    """Studio page returns 200 and renders the main heading.
    NOTE: h1 is 'Pre-Viz Engine' (logo). 'Create Your Scene' is the h2 — use level=2.
    """
    page.goto(studio_url)
    expect(page).to_have_title("Pre-Viz Studio")
    expect(page.get_by_role("heading", name="Create Your Scene", level=2)).to_be_visible()


@pytest.mark.smoke
def test_studio_nav_links_visible(page: Page, studio_url: str):
    """All three nav links are present in the header."""
    page.goto(studio_url)
    expect(page.get_by_role("link", name="Studio")).to_be_visible()
    expect(page.get_by_role("link", name="Stock Footage")).to_be_visible()
    expect(page.get_by_role("link", name="History")).to_be_visible()


@pytest.mark.smoke
def test_studio_prompt_textarea_visible(page: Page, studio_url: str):
    """The Direct Prompt textarea is rendered and interactive."""
    page.goto(studio_url)
    textarea = page.locator("textarea").first
    expect(textarea).to_be_visible()
    expect(textarea).to_be_editable()


@pytest.mark.smoke
def test_studio_generate_button_visible(page: Page, studio_url: str):
    """The Generate button is rendered and visible.
    NOTE: button is intentionally disabled when textarea is empty — only check visibility here.
    Enabled state is tested in test_studio.py once a prompt is filled.
    """
    page.goto(studio_url)
    btn = page.get_by_role("button", name=lambda n: "Generate" in n)
    expect(btn).to_be_visible()


# ---------------------------------------------------------------------------
# History
# ---------------------------------------------------------------------------

@pytest.mark.smoke
def test_history_page_loads(page: Page, history_url: str):
    """History page renders its main heading."""
    page.goto(history_url)
    expect(page.get_by_role("heading", name="Video History")).to_be_visible()


@pytest.mark.smoke
def test_history_tabs_visible(page: Page, history_url: str):
    """Your Videos and All Videos tabs are present."""
    page.goto(history_url)
    expect(page.get_by_role("button", name="Your Videos")).to_be_visible()
    expect(page.get_by_role("button", name="All Videos")).to_be_visible()


# ---------------------------------------------------------------------------
# Stock Footage
# ---------------------------------------------------------------------------

@pytest.mark.smoke
def test_stock_footage_page_loads(page: Page, stock_footage_url: str):
    """Stock Footage page renders its heading."""
    page.goto(stock_footage_url)
    expect(page.get_by_role("heading", name="Stock Footage Generator")).to_be_visible()


@pytest.mark.smoke
def test_stock_footage_parse_button_visible(page: Page, stock_footage_url: str):
    """Parse Script button is rendered and visible.
    NOTE: disabled when script textarea is empty — same guard as Studio Generate button.
    """
    page.goto(stock_footage_url)
    btn = page.get_by_role("button", name="Parse Script")
    expect(btn).to_be_visible()
