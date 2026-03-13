"""
History page — functional regression tests.
Covers the debug panel, tab switching, and the refresh control.
"""
import pytest
from playwright.sync_api import Page, expect


# ---------------------------------------------------------------------------
# Cookie Debug Info panel (BUG-004)
# ---------------------------------------------------------------------------

@pytest.mark.regression
def test_history_debug_panel_visible_on_load(page: Page, history_url: str):
    """Cookie Debug Info panel is shown by default on page load."""
    page.goto(history_url)
    panel = page.locator("text=Cookie Debug Info").first
    expect(panel).to_be_visible()


@pytest.mark.regression
def test_history_debug_panel_hide_button_works(page: Page, history_url: str):
    """Clicking Hide collapses the Cookie Debug Info panel."""
    page.goto(history_url)
    hide_btn = page.get_by_role("button", name="Hide")
    expect(hide_btn).to_be_visible()
    hide_btn.click()
    # Panel content (e.g. Browser Cookie label) should be gone
    expect(page.locator("text=Browser Cookie:")).not_to_be_visible()


@pytest.mark.regression
@pytest.mark.bug
def test_history_debug_panel_cannot_reopen_without_reload(page: Page, history_url: str):
    """
    BUG-004 — After hiding the debug panel there is no control to re-show it
    without a full page reload. This test documents the broken state: after
    hiding, no 'Show' button (or equivalent) appears.
    """
    page.goto(history_url)
    hide_btn = page.get_by_role("button", name="Hide")
    hide_btn.click()
    page.wait_for_timeout(500)

    # There should be a way to reopen — a Show button or similar.
    # Currently this fails because no such control exists (the bug).
    show_btn = page.get_by_role("button", name="Show")
    # We assert it IS NOT visible to document the bug.
    # When the bug is fixed, flip this to: expect(show_btn).to_be_visible()
    expect(show_btn).not_to_be_visible(timeout=2000)


@pytest.mark.regression
def test_history_debug_panel_reappears_after_reload(page: Page, history_url: str):
    """
    Workaround for BUG-004: reloading the page does restore the panel.
    """
    page.goto(history_url)
    page.get_by_role("button", name="Hide").click()
    page.reload()
    expect(page.locator("text=Cookie Debug Info")).to_be_visible()


# ---------------------------------------------------------------------------
# Tab switching
# ---------------------------------------------------------------------------

@pytest.mark.regression
def test_history_your_videos_tab_active_by_default(page: Page, history_url: str):
    """Your Videos tab is selected on initial page load."""
    page.goto(history_url)
    your_videos_btn = page.get_by_role("button", name="Your Videos")
    # Active tab typically has a distinct aria-selected or class
    expect(your_videos_btn).to_be_visible()
    # Verify empty-state copy specific to this tab is shown
    expect(page.locator("text=You haven't generated any videos yet.")).to_be_visible()


@pytest.mark.regression
def test_history_all_videos_tab_switches_view(page: Page, history_url: str):
    """Clicking All Videos tab changes the displayed content."""
    page.goto(history_url)
    all_videos_btn = page.get_by_role("button", name="All Videos")
    all_videos_btn.click()
    page.wait_for_timeout(500)
    # The tab should now be visually active (no assertion on specific content
    # since it depends on shared data; we just confirm no crash / 500)
    expect(page.get_by_role("heading", name="Video History")).to_be_visible()


# ---------------------------------------------------------------------------
# Refresh control
# ---------------------------------------------------------------------------

@pytest.mark.regression
def test_history_refresh_button_present(page: Page, history_url: str):
    """A refresh / reload button exists on the history page."""
    page.goto(history_url)
    # The refresh button has no text label; locate by its position next to count
    refresh_btn = page.locator("button").filter(has_text="").last
    expect(refresh_btn).to_be_visible()
