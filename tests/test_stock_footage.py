"""
Stock Footage Generator page — functional regression tests.
"""
import pytest
from playwright.sync_api import Page, expect


# ---------------------------------------------------------------------------
# Page structure
# ---------------------------------------------------------------------------

@pytest.mark.regression
def test_stock_footage_script_textarea_visible(page: Page, stock_footage_url: str):
    """Script Text textarea is visible and editable."""
    page.goto(stock_footage_url)
    textarea = page.get_by_label("Script Text")
    expect(textarea).to_be_visible()
    expect(textarea).to_be_editable()


@pytest.mark.regression
def test_stock_footage_script_textarea_placeholder(page: Page, stock_footage_url: str):
    """Script textarea shows a meaningful placeholder when empty."""
    page.goto(stock_footage_url)
    textarea = page.get_by_label("Script Text")
    placeholder = textarea.get_attribute("placeholder")
    assert placeholder and len(placeholder) > 0, "Textarea has no placeholder text"


@pytest.mark.regression
def test_stock_footage_script_textarea_accepts_input(page: Page, stock_footage_url: str):
    """User can type a script into the textarea."""
    page.goto(stock_footage_url)
    textarea = page.get_by_label("Script Text")
    sample_script = "INT. COFFEE SHOP - DAY\nA barista pours latte art into a ceramic cup."
    textarea.fill(sample_script)
    expect(textarea).to_have_value(sample_script)


# ---------------------------------------------------------------------------
# Video Generation Settings
# ---------------------------------------------------------------------------

@pytest.mark.regression
def test_stock_footage_duration_dropdown_options(page: Page, stock_footage_url: str):
    """Video Duration dropdown has the expected options."""
    page.goto(stock_footage_url)
    dropdown = page.get_by_label("Video Duration")
    options = dropdown.locator("option").all_text_contents()
    assert "4 seconds" in options
    assert "8 seconds" in options
    assert "12 seconds" in options


@pytest.mark.regression
def test_stock_footage_aspect_ratio_options(page: Page, stock_footage_url: str):
    """Aspect Ratio dropdown has Landscape and Portrait options."""
    page.goto(stock_footage_url)
    dropdown = page.get_by_label("Aspect Ratio")
    options = dropdown.locator("option").all_text_contents()
    assert "Landscape" in options
    assert "Portrait" in options


@pytest.mark.regression
def test_stock_footage_high_quality_warning_shown_when_enabled(page: Page, stock_footage_url: str):
    """
    Enabling High Quality Mode shows a warning that generation takes 3x longer.
    (On Stock Footage the toggle appears to be ON by default — verify warning is visible.)
    """
    page.goto(stock_footage_url)
    warning = page.locator("text=High quality mode can take 3x longer")
    toggle = page.get_by_label("High Quality Mode")
    if toggle.is_checked():
        expect(warning).to_be_visible()
    else:
        expect(warning).not_to_be_visible()
        toggle.click()
        expect(warning).to_be_visible()


# ---------------------------------------------------------------------------
# Parse Script button
# ---------------------------------------------------------------------------

@pytest.mark.regression
@pytest.mark.bug
def test_stock_footage_hq_inconsistent_default(page: Page, stock_footage_url: str, studio_url: str):
    """
    BUG-007 — High Quality Mode defaults differ between pages:
    Studio = OFF, Stock Footage = ON. This is inconsistent and unexpected.
    Users switching between pages will get different generation behaviour
    without realising HQ state changed.
    """
    # Studio: HQ should default OFF (grey toggle, no warning)
    page.goto(studio_url)
    expect(page.locator("text=High quality mode can take 3x longer")).not_to_be_visible()

    # Stock Footage: HQ defaults ON (green toggle, warning visible) — the bug
    page.goto(stock_footage_url)
    expect(page.locator("text=High quality mode can take 3x longer")).to_be_visible(
        # Remove this timeout once the bug is fixed and defaults are aligned
    )


@pytest.mark.regression
def test_stock_footage_parse_requires_script_input(page: Page, stock_footage_url: str):
    """
    Clicking Parse Script with an empty textarea should not send a request
    (validation should block empty submission).
    """
    page.goto(stock_footage_url)
    submitted = {"value": False}

    def on_request(request):
        if "parse" in request.url.lower() or "script" in request.url.lower():
            submitted["value"] = True

    page.on("request", on_request)
    page.get_by_role("button", name="Parse Script").click()
    page.wait_for_timeout(2000)

    assert not submitted["value"], "Parse Script fired with empty input — expected validation."
