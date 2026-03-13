"""
Navigation tests — verify routing between all three pages works correctly
and that the active nav link is highlighted on each route.
"""
import pytest
from playwright.sync_api import Page, expect


BASE_URL = "https://previz-engine-m1mm9ayva-valid.vercel.app"


@pytest.mark.regression
def test_nav_studio_link_goes_to_studio(page: Page, studio_url: str):
    """Clicking Studio nav link lands on the Studio page."""
    page.goto(studio_url + "/history")  # start elsewhere
    page.get_by_role("link", name="Studio").click()
    expect(page).to_have_url(studio_url)
    expect(page.get_by_role("heading", name="Create Your Scene")).to_be_visible()


@pytest.mark.regression
def test_nav_history_link_goes_to_history(page: Page, studio_url: str, history_url: str):
    """Clicking History nav link navigates to /history."""
    page.goto(studio_url)
    page.get_by_role("link", name="History").click()
    expect(page).to_have_url(history_url)
    expect(page.get_by_role("heading", name="Video History")).to_be_visible()


@pytest.mark.regression
def test_nav_stock_footage_link_goes_to_stock_footage(
    page: Page, studio_url: str, stock_footage_url: str
):
    """Clicking Stock Footage nav link navigates to /stock-footage."""
    page.goto(studio_url)
    page.get_by_role("link", name="Stock Footage").click()
    expect(page).to_have_url(stock_footage_url)
    expect(page.get_by_role("heading", name="Stock Footage Generator")).to_be_visible()


@pytest.mark.regression
def test_nav_logo_link_returns_to_studio(page: Page, history_url: str, studio_url: str):
    """Clicking the logo from any page returns to the Studio (root)."""
    page.goto(history_url)
    page.get_by_role("link", name="Pre-Viz Engine").click()
    expect(page).to_have_url(studio_url)


@pytest.mark.regression
def test_nav_active_state_studio(page: Page, studio_url: str):
    """Studio nav item has a visually distinct active state when on /."""
    page.goto(studio_url)
    studio_link = page.get_by_role("link", name="Studio")
    # Active items typically have a different background or border.
    # We assert the element has some distinguishing attribute/class vs others.
    studio_class = studio_link.get_attribute("class") or ""
    history_link = page.get_by_role("link", name="History")
    history_class = history_link.get_attribute("class") or ""
    assert studio_class != history_class, (
        "Active nav item (Studio) should have a different class/style than inactive items"
    )


@pytest.mark.regression
def test_nav_active_state_history(page: Page, history_url: str, studio_url: str):
    """History nav item has a visually distinct active state when on /history."""
    page.goto(history_url)
    history_link = page.get_by_role("link", name="History")
    studio_link = page.get_by_role("link", name="Studio")
    history_class = history_link.get_attribute("class") or ""
    studio_class = studio_link.get_attribute("class") or ""
    assert history_class != studio_class, (
        "Active nav item (History) should differ from inactive items"
    )


@pytest.mark.regression
def test_direct_url_studio(page: Page, studio_url: str):
    """Direct navigation to / loads Studio correctly."""
    page.goto(studio_url)
    expect(page.get_by_role("heading", name="Create Your Scene")).to_be_visible()


@pytest.mark.regression
def test_direct_url_history(page: Page, history_url: str):
    """Direct navigation to /history loads History correctly."""
    page.goto(history_url)
    expect(page.get_by_role("heading", name="Video History")).to_be_visible()


@pytest.mark.regression
def test_direct_url_stock_footage(page: Page, stock_footage_url: str):
    """Direct navigation to /stock-footage loads Stock Footage correctly."""
    page.goto(stock_footage_url)
    expect(page.get_by_role("heading", name="Stock Footage Generator")).to_be_visible()
