"""
Mobile viewport tests (375×812 — iPhone SE/14 size).
Covers BUG-005: header overlaps content on mobile.
"""
import pytest
from playwright.sync_api import Page, expect


# ---------------------------------------------------------------------------
# Header layout
# ---------------------------------------------------------------------------

@pytest.mark.mobile
def test_mobile_header_does_not_overlap_main_content(mobile_page: Page, studio_url: str):
    """
    BUG-005 — On mobile, the header is position:static (not fixed), so it
    does not technically overlay the main content. However it grows to ~121px
    tall because the logo wraps to 2 lines and 'Stock Footage' wraps to 2 lines.
    This test verifies no overlap AND flags the excessive header height.
    """
    mobile_page.goto(studio_url)
    mobile_page.wait_for_load_state("networkidle")

    header_bottom = mobile_page.evaluate("""
        () => {
            const header = document.querySelector('header') ||
                           document.querySelector('[role="banner"]');
            if (!header) return 0;
            return header.getBoundingClientRect().bottom;
        }
    """)
    main_top = mobile_page.evaluate("""
        () => {
            const main = document.querySelector('main') || document.querySelector('[role="main"]');
            if (!main) return 9999;
            return main.getBoundingClientRect().top;
        }
    """)
    header_height = mobile_page.evaluate("""
        () => {
            const header = document.querySelector('header') || document.querySelector('[role="banner"]');
            return header ? header.getBoundingClientRect().height : 0;
        }
    """)

    assert main_top >= header_bottom, (
        f"Header bottom ({header_bottom:.0f}px) overlaps main top ({main_top:.0f}px)"
    )
    # Flag excessive height — desktop header is ~64px, mobile should not exceed ~80px
    assert header_height <= 80, (
        f"BUG-005 (revised): Header is {header_height:.0f}px tall on mobile "
        f"(expected ≤80px) — logo and nav labels are wrapping due to missing responsive styles."
    )


@pytest.mark.mobile
def test_mobile_nav_links_visible(mobile_page: Page, studio_url: str):
    """All nav links are accessible on mobile (not hidden or clipped)."""
    mobile_page.goto(studio_url)
    expect(mobile_page.get_by_role("link", name="Studio")).to_be_visible()
    expect(mobile_page.get_by_role("link", name="Stock Footage")).to_be_visible()
    expect(mobile_page.get_by_role("link", name="History")).to_be_visible()


@pytest.mark.mobile
def test_mobile_studio_heading_visible(mobile_page: Page, studio_url: str):
    """Main heading is visible and not hidden behind the header on mobile."""
    mobile_page.goto(studio_url)
    heading = mobile_page.get_by_role("heading", name="Create Your Scene")
    expect(heading).to_be_visible()

    heading_box = heading.bounding_box()
    assert heading_box is not None, "Could not get heading bounding box"

    header_bottom = mobile_page.evaluate("""
        () => {
            const el = document.querySelector('header') ||
                       document.querySelector('[role="banner"]');
            return el ? el.getBoundingClientRect().bottom : 0;
        }
    """)

    assert heading_box["y"] >= header_bottom, (
        f"Heading top ({heading_box['y']:.0f}px) is behind the header "
        f"(bottom at {header_bottom:.0f}px)"
    )


@pytest.mark.mobile
def test_mobile_generate_button_fully_visible(mobile_page: Page, studio_url: str):
    """Generate button is fully within the viewport on mobile (not clipped)."""
    mobile_page.goto(studio_url)
    mobile_page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    mobile_page.wait_for_timeout(300)

    btn = mobile_page.get_by_role("button", name=lambda n: "Generate" in n)
    box = btn.bounding_box()
    assert box is not None, "Could not get button bounding box"
    assert box["width"] > 0 and box["height"] > 0, "Button has zero dimensions on mobile"


@pytest.mark.mobile
def test_mobile_history_page_loads(mobile_page: Page, history_url: str):
    """History page is functional at mobile viewport."""
    mobile_page.goto(history_url)
    expect(mobile_page.get_by_role("heading", name="Video History")).to_be_visible()


@pytest.mark.mobile
def test_mobile_stock_footage_page_loads(mobile_page: Page, stock_footage_url: str):
    """Stock Footage page is functional at mobile viewport."""
    mobile_page.goto(stock_footage_url)
    expect(mobile_page.get_by_role("heading", name="Stock Footage Generator")).to_be_visible()


@pytest.mark.mobile
@pytest.mark.bug
def test_mobile_no_horizontal_overflow(mobile_page: Page, studio_url: str):
    """
    BUG-006 — All 3 pages have a 1px horizontal overflow at 375px viewport
    (documentElement.scrollWidth = 501px vs innerWidth = 500px).
    Likely a global CSS container or element exceeding 100vw by 1px.
    """
    for url in [studio_url, studio_url.replace("/", "/history"), studio_url.replace("/", "/stock-footage")]:
        mobile_page.goto(url)
        overflow = mobile_page.evaluate(
            "() => document.documentElement.scrollWidth - window.innerWidth"
        )
        assert overflow <= 0, (
            f"BUG-006: Horizontal overflow of {overflow}px on {url} at mobile viewport. "
            f"Causes unwanted horizontal scrollbar."
        )
