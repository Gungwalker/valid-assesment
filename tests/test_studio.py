"""
Studio page — functional regression tests.
Covers prompt input, video count, generation options, and the generate button.
"""
import pytest
from playwright.sync_api import Page, expect


# ---------------------------------------------------------------------------
# Prompt textarea
# ---------------------------------------------------------------------------

@pytest.mark.regression
def test_studio_prompt_placeholder_is_not_interactive_text(page: Page, studio_url: str):
    """
    BUG-001 — The placeholder text looks like editable cinematic copy, which
    misleads users into thinking it is pre-filled content they can select or
    move. This test verifies the textarea VALUE is empty on first load (i.e.
    placeholder, not actual value), confirming the misleading UX.
    """
    page.goto(studio_url)
    textarea = page.locator("textarea").first
    # The textarea should have no pre-filled value — only placeholder text.
    actual_value = textarea.input_value()
    assert actual_value == "", (
        f"Expected empty textarea value (placeholder only), got: {repr(actual_value)}"
    )


@pytest.mark.regression
def test_studio_prompt_accepts_user_input(page: Page, studio_url: str):
    """User can clear the placeholder and type a custom prompt."""
    page.goto(studio_url)
    textarea = page.locator("textarea").first
    textarea.click()
    textarea.fill("A wide shot of a sunset over the ocean.")
    expect(textarea).to_have_value("A wide shot of a sunset over the ocean.")


@pytest.mark.regression
def test_studio_prompt_accepts_long_text(page: Page, studio_url: str):
    """Textarea handles a long cinematic prompt without truncation."""
    page.goto(studio_url)
    long_prompt = (
        "An aerial drone shot slowly descending over a misty rainforest at dawn. "
        "Golden light filters through the canopy. A river winds through the valley below. "
        "Subtle lens flare as the camera rotates 360 degrees. 4K, cinematic grade, slow motion."
    )
    textarea = page.locator("textarea").first
    textarea.fill(long_prompt)
    expect(textarea).to_have_value(long_prompt)


# ---------------------------------------------------------------------------
# Number of Videos to Generate
# ---------------------------------------------------------------------------

@pytest.mark.regression
def test_studio_video_count_default_is_three(page: Page, studio_url: str):
    """Number of Videos input defaults to 3."""
    page.goto(studio_url)
    count_input = page.get_by_label("Number of Videos to Generate")
    expect(count_input).to_have_value("3")


@pytest.mark.regression
def test_studio_video_count_min_is_one(page: Page, studio_url: str):
    """Entering 0 should be rejected or clamped — minimum is 1."""
    page.goto(studio_url)
    count_input = page.get_by_label("Number of Videos to Generate")
    count_input.fill("0")
    count_input.press("Tab")
    value = int(count_input.input_value())
    assert value >= 1, f"Expected min value ≥ 1, got {value}"


@pytest.mark.regression
def test_studio_video_count_max_is_five(page: Page, studio_url: str):
    """Entering 6 should be rejected or clamped — maximum is 5."""
    page.goto(studio_url)
    count_input = page.get_by_label("Number of Videos to Generate")
    count_input.fill("6")
    count_input.press("Tab")
    value = int(count_input.input_value())
    assert value <= 5, f"Expected max value ≤ 5, got {value}"


@pytest.mark.regression
def test_studio_generate_button_reflects_video_count(page: Page, studio_url: str):
    """Generate button label updates when video count changes."""
    page.goto(studio_url)
    count_input = page.get_by_label("Number of Videos to Generate")
    count_input.fill("1")
    count_input.press("Tab")
    btn = page.get_by_role("button", name=lambda n: "Generate" in n)
    # Button text should reflect the selected count
    btn_text = btn.inner_text()
    assert "1" in btn_text, (
        f"Expected button to mention '1' video after setting count to 1, got: {repr(btn_text)}"
    )


# ---------------------------------------------------------------------------
# Video Generation Options
# ---------------------------------------------------------------------------

@pytest.mark.regression
def test_studio_duration_dropdown_options(page: Page, studio_url: str):
    """Video Duration dropdown contains the expected options."""
    page.goto(studio_url)
    dropdown = page.get_by_label("Video Duration")
    options = dropdown.locator("option").all_text_contents()
    assert "4 seconds" in options
    assert "8 seconds" in options
    assert "12 seconds" in options


@pytest.mark.regression
def test_studio_duration_dropdown_default(page: Page, studio_url: str):
    """Video Duration defaults to 8 seconds."""
    page.goto(studio_url)
    dropdown = page.get_by_label("Video Duration")
    expect(dropdown).to_have_value("8")


@pytest.mark.regression
def test_studio_duration_dropdown_can_change(page: Page, studio_url: str):
    """User can change Video Duration to 4 seconds."""
    page.goto(studio_url)
    dropdown = page.get_by_label("Video Duration")
    dropdown.select_option("4")
    expect(dropdown).to_have_value("4")


@pytest.mark.regression
def test_studio_aspect_ratio_options(page: Page, studio_url: str):
    """Aspect Ratio dropdown contains Landscape and Portrait."""
    page.goto(studio_url)
    dropdown = page.get_by_label("Aspect Ratio")
    options = dropdown.locator("option").all_text_contents()
    assert "Landscape" in options
    assert "Portrait" in options


@pytest.mark.regression
def test_studio_aspect_ratio_default(page: Page, studio_url: str):
    """Aspect Ratio defaults to Landscape."""
    page.goto(studio_url)
    dropdown = page.get_by_label("Aspect Ratio")
    expect(dropdown).to_have_value("landscape")


@pytest.mark.regression
def test_studio_high_quality_toggle_clickable(page: Page, studio_url: str):
    """High Quality Mode toggle can be toggled on and off."""
    page.goto(studio_url)
    # HQ toggle is a <button> styled as a switch (no checkbox/aria-checked).
    # Locate by Tailwind classes unique to this toggle.
    toggle = page.locator("button.rounded-full.inline-flex")
    expect(toggle).to_be_visible()
    # Click ON — warning banner should appear
    toggle.click()
    expect(page.locator("text=High quality mode can take 3x longer")).to_be_visible()
    # Click OFF — warning should disappear
    toggle.click()
    expect(page.locator("text=High quality mode can take 3x longer")).not_to_be_visible()


# ---------------------------------------------------------------------------
# Generate button behaviour (no real API call)
# ---------------------------------------------------------------------------

@pytest.mark.regression
def test_studio_generate_button_requires_non_empty_prompt(page: Page, studio_url: str):
    """
    Submitting with an empty prompt should either prevent submission or show
    an error — the API should not be called with a blank prompt.
    """
    page.goto(studio_url)
    textarea = page.locator("textarea").first
    textarea.fill("")  # clear any value

    btn = page.get_by_role("button", name=lambda n: "Generate" in n)

    # Listen for any navigation or dialog that would indicate submission went through
    submitted = {"value": False}

    def on_request(request):
        if "generate" in request.url.lower() or "sora" in request.url.lower():
            submitted["value"] = True

    page.on("request", on_request)
    btn.click()
    page.wait_for_timeout(2000)

    assert not submitted["value"], (
        "Generate was triggered with an empty prompt — expected validation to block it."
    )
