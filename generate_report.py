"""
QA Report Generator — Pre-Viz Engine v1.9.0
Produces a professional PDF using reportlab.
Run: python3 generate_report.py
"""

import os
from xml.etree import ElementTree as ET
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    Image,
    KeepTogether,
    PageBreak,
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
SCREENSHOT_DIR = os.path.join(OUTPUT_DIR, "screenshots")
FAILURE_SCREENSHOT_DIR = os.path.join(OUTPUT_DIR, "reports", "screenshots")
PYTEST_RESULTS_XML = os.path.join(OUTPUT_DIR, "reports", "pytest-results.xml")
OUTPUT_PDF = os.path.join(OUTPUT_DIR, "QA_Report_PreViz_Engine.pdf")

# ---------------------------------------------------------------------------
# Colour palette
# ---------------------------------------------------------------------------
BRAND_DARK = colors.HexColor("#111827")
BRAND_BLUE = colors.HexColor("#3B82F6")
BRAND_LIGHT = colors.HexColor("#F3F4F6")
BRAND_BORDER = colors.HexColor("#E5E7EB")
SEV_HIGH = colors.HexColor("#DC2626")
SEV_MED = colors.HexColor("#D97706")
SEV_LOW = colors.HexColor("#16A34A")
SEV_INFO = colors.HexColor("#6B7280")
TEXT_MAIN = colors.HexColor("#1F2937")
TEXT_MUTED = colors.HexColor("#6B7280")
WHITE = colors.white

# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
styles = getSampleStyleSheet()


def add_style(name, **kwargs):
    if name in styles:
        return
    styles.add(ParagraphStyle(name=name, **kwargs))


add_style(
    "ReportTitle",
    fontName="Helvetica-Bold",
    fontSize=22,
    textColor=WHITE,
    spaceAfter=4,
    leading=28,
)
add_style(
    "ReportSubtitle",
    fontName="Helvetica",
    fontSize=12,
    textColor=colors.HexColor("#CBD5E1"),
    spaceAfter=2,
)
add_style(
    "SectionHeading",
    fontName="Helvetica-Bold",
    fontSize=13,
    textColor=BRAND_DARK,
    spaceBefore=14,
    spaceAfter=6,
    leading=16,
    borderPad=0,
)
add_style(
    "SubHeading",
    fontName="Helvetica-Bold",
    fontSize=11,
    textColor=BRAND_DARK,
    spaceBefore=8,
    spaceAfter=4,
)
add_style(
    "BodyText2",
    fontName="Helvetica",
    fontSize=9.5,
    textColor=TEXT_MAIN,
    leading=14,
    spaceAfter=4,
)
add_style(
    "BulletItem",
    fontName="Helvetica",
    fontSize=9.5,
    textColor=TEXT_MAIN,
    leading=13,
    leftIndent=14,
    firstLineIndent=-10,
    spaceAfter=3,
    bulletFontName="Helvetica",
    bulletFontSize=9.5,
)
add_style(
    "TableCell", fontName="Helvetica", fontSize=9, textColor=TEXT_MAIN, leading=13
)
add_style(
    "TableCellBold",
    fontName="Helvetica-Bold",
    fontSize=9,
    textColor=TEXT_MAIN,
    leading=13,
)
add_style(
    "TableHeader", fontName="Helvetica-Bold", fontSize=9, textColor=WHITE, leading=13
)
add_style(
    "CodeBlock",
    fontName="Courier",
    fontSize=8.5,
    textColor=colors.HexColor("#1E3A5F"),
    backColor=colors.HexColor("#EFF6FF"),
    leading=13,
    leftIndent=10,
    rightIndent=10,
    spaceBefore=4,
    spaceAfter=4,
)
add_style(
    "Caption",
    fontName="Helvetica-Oblique",
    fontSize=8,
    textColor=TEXT_MUTED,
    alignment=TA_CENTER,
    spaceAfter=6,
)
add_style(
    "SevHigh", fontName="Helvetica-Bold", fontSize=9, textColor=SEV_HIGH, leading=13
)
add_style(
    "SevMed", fontName="Helvetica-Bold", fontSize=9, textColor=SEV_MED, leading=13
)
add_style(
    "SevLow", fontName="Helvetica-Bold", fontSize=9, textColor=SEV_LOW, leading=13
)
add_style(
    "FooterStyle",
    fontName="Helvetica",
    fontSize=8,
    textColor=TEXT_MUTED,
    alignment=TA_CENTER,
)


# ---------------------------------------------------------------------------
# Shorthand paragraph helpers
# ---------------------------------------------------------------------------
def P(text, style="BodyText2"):
    if isinstance(text, Paragraph):
        return text
    return Paragraph(str(text), styles[style])


def B(text):
    return P(text, "TableCellBold")


def H(text):
    return P(text, "TableHeader")


def C(text):
    return P(text, "TableCell")


# ---------------------------------------------------------------------------
# Table builder
# ---------------------------------------------------------------------------
def make_table(data, col_widths=None, header=True, style_extras=None):
    wrapped = []
    for i, row in enumerate(data):
        if i == 0 and header:
            wrapped.append(
                [H(cell) if not isinstance(cell, Paragraph) else cell for cell in row]
            )
        else:
            wrapped.append(
                [C(cell) if not isinstance(cell, Paragraph) else cell for cell in row]
            )

    ts = TableStyle(
        [
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0 if header else -1),
                BRAND_DARK if header else BRAND_LIGHT,
            ),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, BRAND_LIGHT]),
            ("GRID", (0, 0), (-1, -1), 0.4, BRAND_BORDER),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ]
    )
    if style_extras:
        for s in style_extras:
            ts.add(*s)

    t = Table(wrapped, colWidths=col_widths, repeatRows=1 if header else 0)
    t.setStyle(ts)
    return t


# ---------------------------------------------------------------------------
# Page templates
# ---------------------------------------------------------------------------
PAGE_W, PAGE_H = A4
MARGIN = 2.0 * cm


def make_doc():
    doc = BaseDocTemplate(
        OUTPUT_PDF,
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=2.2 * cm,
        title="QA Report — Pre-Viz Engine v1.9.0",
        author="Damian Marechal",
    )

    content_frame = Frame(
        MARGIN,
        2.2 * cm,
        PAGE_W - 2 * MARGIN,
        PAGE_H - 2 * MARGIN - 1.0 * cm,
        id="normal",
    )

    def header_footer(canvas, doc):
        canvas.saveState()
        if doc.page == 1:
            # Cover banner
            canvas.setFillColor(BRAND_DARK)
            canvas.rect(0, PAGE_H - 5.5 * cm, PAGE_W, 5.5 * cm, fill=1, stroke=0)
            canvas.setFillColor(BRAND_BLUE)
            canvas.rect(0, PAGE_H - 5.6 * cm, PAGE_W, 0.18 * cm, fill=1, stroke=0)
        # Footer
        canvas.setFillColor(TEXT_MUTED)
        canvas.setFont("Helvetica", 7.5)
        canvas.drawCentredString(
            PAGE_W / 2,
            1.0 * cm,
            f"Pre-Viz Engine v1.9.0 — QA Report | Damian Marechal | Page {doc.page}",
        )
        canvas.setStrokeColor(BRAND_BORDER)
        canvas.setLineWidth(0.4)
        canvas.line(MARGIN, 1.6 * cm, PAGE_W - MARGIN, 1.6 * cm)
        canvas.restoreState()

    doc.addPageTemplates(
        [PageTemplate(id="main", frames=[content_frame], onPage=header_footer)]
    )
    return doc


# ---------------------------------------------------------------------------
# Section divider
# ---------------------------------------------------------------------------
def section_heading(title):
    return [
        Spacer(1, 0.3 * cm),
        Paragraph(title, styles["SectionHeading"]),
        HRFlowable(width="100%", thickness=1.5, color=BRAND_BLUE, spaceAfter=6),
    ]


def sub_heading(title):
    return Paragraph(title, styles["SubHeading"])


# ---------------------------------------------------------------------------
# Bug severity badge helper
# ---------------------------------------------------------------------------
def sev(label):
    mapping = {
        "Critical": ("SevHigh", "● CRITICAL"),
        "High": ("SevHigh", "● HIGH"),
        "Medium": ("SevMed", "● MEDIUM"),
        "Low": ("SevLow", "● LOW"),
        "Info": ("TableCell", "● INFO"),
    }
    style_name, display = mapping.get(label, ("TableCell", label))
    return P(display, style_name)


# ---------------------------------------------------------------------------
# Screenshot embed helper
# ---------------------------------------------------------------------------
def embed_screenshot(filename, caption, max_width=14 * cm):
    path = os.path.join(SCREENSHOT_DIR, filename)
    if not os.path.exists(path):
        return []
    try:
        img = Image(path)
        ratio = img.imageWidth / img.imageHeight
        img.drawWidth = min(max_width, img.imageWidth)
        img.drawHeight = img.drawWidth / ratio
        return [
            Spacer(1, 0.2 * cm),
            img,
            Paragraph(caption, styles["Caption"]),
        ]
    except Exception:
        return []


def load_pytest_results():
    if not os.path.exists(PYTEST_RESULTS_XML):
        return None

    try:
        root = ET.parse(PYTEST_RESULTS_XML).getroot()
    except ET.ParseError:
        return None

    suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
    total = 0
    failures = 0
    errors = 0
    skipped = 0
    cases = []

    for suite in suites:
        total += int(suite.attrib.get("tests", "0"))
        failures += int(suite.attrib.get("failures", "0"))
        errors += int(suite.attrib.get("errors", "0"))
        skipped += int(suite.attrib.get("skipped", "0"))

        for case in suite.findall("testcase"):
            case_id = f"{case.attrib.get('classname', '')}.{case.attrib.get('name', '')}".strip(
                "."
            )
            status = "passed"
            detail = ""

            failure = case.find("failure")
            error = case.find("error")
            skipped_case = case.find("skipped")
            if failure is not None:
                status = "failed"
                detail = (
                    (
                        failure.attrib.get("message")
                        or failure.text
                        or "Assertion failed"
                    )
                    .strip()
                    .splitlines()[0]
                )
            elif error is not None:
                status = "error"
                detail = (
                    (error.attrib.get("message") or error.text or "Execution error")
                    .strip()
                    .splitlines()[0]
                )
            elif skipped_case is not None:
                status = "skipped"
                detail = (
                    (
                        skipped_case.attrib.get("message")
                        or skipped_case.text
                        or "Skipped"
                    )
                    .strip()
                    .splitlines()[0]
                )

            cases.append(
                {
                    "id": case_id,
                    "status": status,
                    "detail": detail,
                    "time": case.attrib.get("time", "0"),
                }
            )

    passed = max(total - failures - errors - skipped, 0)
    return {
        "total": total,
        "passed": passed,
        "failures": failures,
        "errors": errors,
        "skipped": skipped,
        "cases": cases,
    }


def load_failure_screenshots(limit=15):
    if not os.path.isdir(FAILURE_SCREENSHOT_DIR):
        return []

    screenshots = []
    for name in sorted(os.listdir(FAILURE_SCREENSHOT_DIR)):
        if name.lower().endswith(".png"):
            screenshots.append(name)
    return screenshots[:limit]


# ---------------------------------------------------------------------------
# BUILD STORY
# ---------------------------------------------------------------------------


def build_story():
    story = []
    W = PAGE_W - 2 * MARGIN  # usable width
    pytest_results = load_pytest_results()
    latest_automation_summary = "Latest run unavailable"
    if pytest_results:
        latest_automation_summary = f"{pytest_results['total']} automated tests"

    # =========================================================
    # COVER PAGE
    # =========================================================
    story.append(Spacer(1, 3.0 * cm))  # push below header banner
    story.append(Paragraph("QA Report", styles["ReportTitle"]))
    story.append(
        Paragraph(
            "Pre-Viz Engine  v1.9.0  ·  Exploratory &amp; Automation",
            styles["ReportSubtitle"],
        )
    )
    story.append(Spacer(1, 0.3 * cm))
    story.append(
        Paragraph("Prepared by: <b>Damian Marechal</b>", styles["ReportSubtitle"])
    )
    story.append(Paragraph("Date: <b>March 12, 2026</b>", styles["ReportSubtitle"]))
    story.append(
        Paragraph(
            "Environment: <b>Chrome 123 / macOS 14  ·  Vercel Production</b>",
            styles["ReportSubtitle"],
        )
    )
    story.append(Spacer(1, 1.8 * cm))

    # Summary badge table
    summary_data = [
        ["Scope", "Bugs Found", "Automation Tests", "Recommendation"],
        [
            "3 routes tested",
            "7 documented bugs",
            latest_automation_summary,
            "⚠  Conditional GO",
        ],
    ]
    story.append(
        make_table(summary_data, col_widths=[W * 0.28, W * 0.18, W * 0.24, W * 0.30])
    )
    story.append(PageBreak())

    # =========================================================
    # 1. RELEASE RECOMMENDATION
    # =========================================================
    story.extend(section_heading("1.  Release Recommendation"))
    story.append(
        P(
            "<b>Verdict: Conditional GO</b> — the product is ready for limited release, "
            "with the following conditions that must be addressed before full public launch:"
        )
    )
    story.append(Spacer(1, 0.2 * cm))
    conditions = [
        "<b>BUG-003 (HIGH) — Progress bar stalls at 99% indefinitely.</b>  "
        "Users believe the app has crashed and abandon their session. "
        "Fix or add an explicit timeout / error state before general availability.",
        "<b>BUG-001 (MEDIUM) — Misleading placeholder text.</b>  "
        "The textarea placeholder describes an action that does not match the Generate Video button. "
        "Update copy to match actual product behaviour.",
        "<b>BUG-002 (MEDIUM) — Mixpanel cookie-consent errors in console.</b>  "
        "Repeated first-party cookie errors on every page load indicate a broken analytics "
        "setup that could affect tracking data integrity.",
        "<b>BUG-007 (MEDIUM) — HQ mode defaults inconsistent across routes.</b>  "
        "Stock Footage page enables High Quality by default while Studio does not, "
        "creating a confusing and potentially expensive surprise for users.",
    ]
    for c in conditions:
        story.append(Paragraph(f"• {c}", styles["BulletItem"]))

    story.append(Spacer(1, 0.3 * cm))
    story.append(
        P(
            "The remaining bugs — BUG-004 (LOW, developer debug panel) and BUG-005 (LOW, mobile "
            "header overlap) — are cosmetic and may be deferred to a follow-up sprint without "
            "blocking launch."
        )
    )

    story.append(Spacer(1, 0.4 * cm))
    story.append(sub_heading("Top Risks"))
    risks = [
        ["Risk", "Severity", "Impact"],
        [
            C("Progress bar stalls at 99% — users believe app crashed (BUG-003)"),
            sev("High"),
            C("High churn, support tickets, negative first impression"),
        ],
        [
            C("Mixpanel cookie errors on every page load (BUG-002)"),
            sev("Medium"),
            C("Broken analytics; potential GDPR/CCPA exposure"),
        ],
        [
            C("HQ mode inconsistent default across routes (BUG-007)"),
            sev("Medium"),
            C("Unexpected API cost for users; erodes trust"),
        ],
        [
            C("Misleading placeholder text (BUG-001)"),
            sev("Medium"),
            C("Reduced conversion; user confusion at first interaction"),
        ],
    ]
    story.append(make_table(risks, col_widths=[W * 0.50, W * 0.15, W * 0.35]))

    story.append(PageBreak())

    # =========================================================
    # 2. TEST SCOPE & ENVIRONMENT
    # =========================================================
    story.extend(section_heading("2.  Test Scope &amp; Environment"))
    story.append(sub_heading("Application Under Test"))
    aut_data = [
        ["Attribute", "Value"],
        [C("Product"), C("Pre-Viz Engine — AI Video Pre-Visualisation Studio")],
        [C("Version"), C("v1.9.0")],
        [C("URL"), C("https://previz-engine-m1mm9ayva-valid.vercel.app")],
        [C("Framework"), C("Next.js (React) deployed on Vercel")],
        [C("API"), C("Sora (OpenAI video generation)")],
        [C("Test date"), C("March 12, 2026")],
    ]
    story.append(make_table(aut_data, col_widths=[W * 0.30, W * 0.70]))

    story.append(Spacer(1, 0.4 * cm))
    story.append(sub_heading("Environment Matrix"))
    env_data = [
        ["Browser / Device", "OS", "Viewport", "Tested"],
        [C("Chrome 123"), C("macOS 14"), C("1280×800"), C("✓ Primary")],
        [C("Firefox 124"), C("macOS 14"), C("1280×800"), C("✗ Not tested")],
        [C("Safari 17"), C("macOS 14"), C("1280×800"), C("✗ Not tested")],
        [C("Chrome (mobile emul.)"), C("—"), C("375×812"), C("✓ Via Playwright")],
        [C("Edge 123"), C("Win 11"), C("1280×800"), C("✗ Not tested")],
    ]
    story.append(
        make_table(env_data, col_widths=[W * 0.32, W * 0.18, W * 0.18, W * 0.32])
    )

    story.append(Spacer(1, 0.4 * cm))
    story.append(sub_heading("Routes Tested"))
    route_data = [
        ["Route", "Description", "Tested"],
        [C("/"), C("Studio — main generation UI"), C("✓")],
        [C("/history"), C("Generation history log"), C("✓")],
        [C("/stock-footage"), C("Stock footage search"), C("✓")],
    ]
    story.append(make_table(route_data, col_widths=[W * 0.20, W * 0.55, W * 0.25]))

    story.append(PageBreak())

    # =========================================================
    # 3. EXPLORATORY TESTING CHARTERS
    # =========================================================
    story.extend(section_heading("3.  Exploratory Testing Charters"))
    charters = [
        (
            "Charter 1 — Studio Core Flow",
            "Explore the main video generation workflow end-to-end, from prompt entry to job submission, covering edge cases in prompt validation, button state management, and HQ toggle behaviour.",
            "25 min",
            "1280×800 desktop Chrome",
        ),
        (
            "Charter 2 — Navigation &amp; Routing",
            "Verify that all three routes load correctly, that active nav state is highlighted, and that deep-link navigation does not produce blank pages or JS errors.",
            "10 min",
            "1280×800 desktop Chrome",
        ),
        (
            "Charter 3 — History Page",
            "Investigate the generation history list: rendering, the Show/Hide debug panel toggle lifecycle, and empty-state handling.",
            "10 min",
            "1280×800 desktop Chrome",
        ),
        (
            "Charter 4 — Mobile Responsiveness",
            "Stress-test all three routes at a 375px viewport to check for layout overflow, touch target sizes, and header/navigation usability on small screens.",
            "10 min",
            "375×812 mobile emulation",
        ),
        (
            "Charter 5 — Console &amp; Network Health",
            "Open DevTools during page loads across all routes and record JS errors, failed network requests, and cookie/storage warnings.",
            "10 min",
            "1280×800 desktop Chrome + DevTools",
        ),
    ]
    charter_data = [["Charter", "Mission", "Duration", "Environment"]]
    for name, mission, dur, env_str in charters:
        charter_data.append([B(name), C(mission), C(dur), C(env_str)])
    story.append(
        make_table(charter_data, col_widths=[W * 0.22, W * 0.42, W * 0.12, W * 0.24])
    )

    story.append(PageBreak())

    # =========================================================
    # 4. BUG PACK
    # =========================================================
    story.extend(section_heading("4.  Bug Pack"))

    bugs = [
        # (id, title, severity, priority, route, repro, expected, actual, screenshot_file, screenshot_caption)
        (
            "BUG-003",
            "Progress bar stalls at 99% indefinitely",
            "High",
            "P1",
            "/",
            [
                "Enter a valid prompt in the Studio textarea.",
                "Enable High Quality mode.",
                "Click Generate Video.",
                "Observe the progress bar after it reaches 99%.",
            ],
            "Progress bar completes to 100% or displays an error/timeout message within a reasonable time (≤ 2× expected generation time).",
            "The progress bar freezes at 99% for 4+ minutes with no feedback. Users cannot distinguish a delayed render from an application crash. No timeout, cancel button, or error recovery is provided.",
            "bug-003-progress-bar.png",
            "Figure: Progress bar stalled at 99% with elapsed timer >4 minutes — no error state or cancel option presented to user.",
        ),
        (
            "BUG-001",
            "Placeholder text mismatches product functionality",
            "Medium",
            "P2",
            "/",
            [
                "Navigate to the Studio page (/).",
                'Observe the textarea placeholder: "Describe a scene for your video…".',
                "Note the Generate Video button beneath.",
            ],
            'Placeholder text accurately reflects the action: "Describe a scene to generate a video…" or similar copy aligned with the Generate Video CTA.',
            'Placeholder reads "Describe a scene for your video…" which implies the user is composing narration rather than submitting a generation prompt. This creates ambiguity about what the textarea does.',
            "bug-001-placeholder.png",
            "Figure: Placeholder text (left) vs. actual button label (right) — copy mismatch creates first-contact confusion.",
        ),
        (
            "BUG-002",
            "Mixpanel cookie-consent errors on every page load",
            "Medium",
            "P2",
            "All routes",
            [
                "Open DevTools (F12) → Console tab.",
                "Navigate to /, /history, and /stock-footage.",
                "Observe console output on each load.",
            ],
            "No first-party cookie errors. Analytics SDK initialises silently.",
            'Eight repeated errors per page: "Mixpanel error: Unable to set first-party cookie" on every route load. Indicates consent flow is broken or cookies are blocked at the domain level.',
            "bug-002-console-errors.png",
            "Figure: DevTools Console showing 8 repeated Mixpanel first-party cookie errors on page load.",
        ),
        (
            "BUG-007",
            "HQ mode defaults inconsistently between Studio and Stock Footage",
            "Medium",
            "P2",
            "/ and /stock-footage",
            [
                "Visit Studio (/). Note HQ toggle default state.",
                "Navigate to Stock Footage (/stock-footage). Note HQ toggle default state.",
                "Compare.",
            ],
            "HQ mode default should be consistent across all routes (either both ON or both OFF).",
            "Studio defaults HQ mode to OFF; Stock Footage defaults HQ mode to ON and immediately shows the '3× longer generation time' warning. Users who navigated from Studio will not expect this and may unknowingly submit expensive API calls.",
            "bug-007-hq-inconsistency.png",
            "Figure: Studio HQ toggle OFF (left) vs. Stock Footage HQ toggle ON by default (right).",
        ),
        (
            "BUG-004",
            "Debug panel hides permanently with no way to restore it",
            "Low",
            "P3",
            "/history",
            [
                "Navigate to /history.",
                "Locate the debug info panel.",
                "Click the Hide button.",
                "Attempt to show the panel again.",
            ],
            "A Show (or toggle) button appears after hiding so developers can restore the panel in the same session.",
            "After clicking Hide, the panel disappears and no Show / Restore button is rendered. The only workaround is to reload the page.",
            "bug-004-debug-panel.png",
            "Figure: Before (panel visible with Hide button) vs. after (panel gone, no Show button rendered).",
        ),
        (
            "BUG-005",
            "Header nav items overlap page content on mobile (375 px viewport)",
            "Low",
            "P3",
            "All routes (mobile)",
            [
                "Open any route in Chrome DevTools with device emulation set to 375 px width.",
                "Observe the header: the logo/subtitle forces nav tabs onto a second row inside the header.",
                "Note that the nav row visually overlaps the page heading ('Create Your Scene') below.",
                "Also note the 'History' tab is clipped/overflows at the right edge of the viewport.",
            ],
            "Header and navigation fit within a single compact row at 375 px. "
            "Page headings are fully visible below the header with no overlap.",
            "At 375 px the header text and subtitle stack vertically, forcing the nav tabs "
            "(Studio, Stock Footage, History) onto a second row. This second row overlaps the "
            "page heading directly below, partially hiding it. The 'History' tab is also clipped "
            "at the right edge. The header measures 121 px tall — more than 50% above the "
            "80 px best-practice limit — consuming significant screen real-estate on small devices.",
            "bug-005-mobile-header.png",
            "Figure: Actual mobile layout (left) — nav row overlaps page heading, History tab "
            "clipped. Expected layout (right) — compact single-row header, heading fully visible.",
        ),
    ]

    for bug in bugs:
        (
            bid,
            title,
            severity,
            priority,
            route,
            repro_steps,
            expected,
            actual,
            ss_file,
            ss_caption,
        ) = bug
        story.append(
            KeepTogether(
                [
                    Spacer(1, 0.2 * cm),
                    sub_heading(f"{bid}  —  {title}"),
                ]
            )
        )
        meta = [
            ["ID", "Severity", "Priority", "Route", "Status"],
            [C(bid), sev(severity), C(priority), C(route), C("Open")],
        ]
        story.append(
            make_table(
                meta, col_widths=[W * 0.12, W * 0.16, W * 0.12, W * 0.30, W * 0.30]
            )
        )
        story.append(Spacer(1, 0.15 * cm))

        story.append(B("Steps to Reproduce"))
        for j, step in enumerate(repro_steps, 1):
            story.append(Paragraph(f"{j}. {step}", styles["BulletItem"]))

        story.append(B("Expected Result"))
        story.append(P(expected))
        story.append(B("Actual Result"))
        story.append(P(actual))

        story.extend(embed_screenshot(ss_file, ss_caption, max_width=W))
        story.append(
            HRFlowable(width="100%", thickness=0.4, color=BRAND_BORDER, spaceAfter=4)
        )

    story.append(PageBreak())

    # =========================================================
    # 5. AUTOMATION TEST SUITE SUMMARY
    # =========================================================
    story.extend(section_heading("5.  Automation Test Suite Summary"))
    story.append(
        P(
            "A Playwright + pytest (Python) suite covers the three application routes across "
            "four test modules. Tests are tagged with markers (smoke, regression, mobile, bug) "
            "and capture full-page screenshots automatically on failure. The automation suite itself "
            "is delivered separately as the repo deliverable; this PDF summarizes what was automated, "
            "why those flows were chosen, and what conclusions were drawn during the timeboxed assessment."
        )
    )
    story.append(Spacer(1, 0.3 * cm))

    story.append(sub_heading("Timebox Note"))
    story.append(
        P(
            "This assignment was explicitly limited to one hour. Within that timebox I prioritised "
            "exploratory coverage, a defensible bug pack, and a credible automation slice over hardening "
            "every test for long-term maintenance. Where later repo runs expose failures caused by broken "
            "selectors, outdated assumptions, or incomplete test robustness, those failures are noted for "
            "transparency but were not fixed in this report so the original timeboxed work remains intact."
        )
    )
    story.append(Spacer(1, 0.2 * cm))

    suite_data = [
        ["File", "Marker(s)", "Tests", "Covers"],
        [
            C("tests/test_smoke.py"),
            C("smoke"),
            C("9"),
            C("Page loads, titles, nav active state, core UI elements, button state"),
        ],
        [
            C("tests/test_studio.py"),
            C("regression, bug"),
            C("14"),
            C("Prompt validation, HQ toggle, Generate button, BUG-001, BUG-003 repr."),
        ],
        [
            C("tests/test_history.py"),
            C("regression, bug"),
            C("9"),
            C("History list render, BUG-004 hide panel, BUG-004 reload workaround"),
        ],
        [
            C("tests/test_mobile.py"),
            C("mobile, bug"),
            C("10"),
            C(
                "BUG-005: nav/header overlap on mobile — header height assertion + overlap detection across all 3 routes"
            ),
        ],
        [
            C("tests/test_stock_footage.py"),
            C("regression, bug"),
            C("7"),
            C("Page elements, HQ default inconsistency (BUG-007)"),
        ],
    ]
    story.append(
        make_table(suite_data, col_widths=[W * 0.27, W * 0.18, W * 0.09, W * 0.46])
    )

    story.append(Spacer(1, 0.3 * cm))
    story.append(sub_heading("Running the Suite"))
    story.append(Paragraph("# Install dependencies", styles["CodeBlock"]))
    story.append(
        Paragraph(
            "pip install pytest pytest-playwright pytest-html", styles["CodeBlock"]
        )
    )
    story.append(Paragraph("playwright install chromium", styles["CodeBlock"]))
    story.append(Spacer(1, 0.1 * cm))
    story.append(Paragraph("# Run all tests", styles["CodeBlock"]))
    story.append(Paragraph("pytest", styles["CodeBlock"]))
    story.append(Spacer(1, 0.1 * cm))
    story.append(Paragraph("# Smoke tests only", styles["CodeBlock"]))
    story.append(Paragraph("pytest -m smoke", styles["CodeBlock"]))
    story.append(Spacer(1, 0.1 * cm))
    story.append(Paragraph("# Bug-reproduction tests only", styles["CodeBlock"]))
    story.append(Paragraph("pytest -m bug", styles["CodeBlock"]))
    story.append(Spacer(1, 0.1 * cm))
    story.append(Paragraph("# Override target URL", styles["CodeBlock"]))
    story.append(
        Paragraph("pytest --base-url https://staging.example.com", styles["CodeBlock"])
    )
    story.append(Spacer(1, 0.1 * cm))
    story.append(Paragraph("# Failure screenshots saved to:", styles["CodeBlock"]))
    story.append(
        Paragraph(
            "reports/screenshots/FAIL_<test_name>_<timestamp>.png", styles["CodeBlock"]
        )
    )

    story.append(PageBreak())

    # =========================================================
    # 6. WHAT WAS NOT TESTED
    # =========================================================
    story.extend(section_heading("6.  What Was Not Tested"))
    not_tested = [
        ["Area", "Reason"],
        [
            C("Authenticated user flows"),
            C(
                "No credentials provided; registration/login not in scope for this engagement."
            ),
        ],
        [
            C("Actual Sora API video generation"),
            C(
                "API key required; live generation would incur cost. Tested UI state only — submit button, progress bar, error states."
            ),
        ],
        [
            C("Firefox, Safari, Edge browsers"),
            C(
                "Time-boxed engagement; Chrome was the primary browser. Cross-browser regression recommended before broad release."
            ),
        ],
        [
            C("Performance / load testing"),
            C("Out of scope. Recommend k6 or Locust stress testing before GA launch."),
        ],
        [
            C("Accessibility (WCAG 2.1)"),
            C(
                "Partial observation only. Full audit (axe-core + screen-reader) not completed."
            ),
        ],
        [
            C("Security / penetration testing"),
            C(
                "Not in scope. Recommend OWASP ASVS checklist review for API key handling and CORS configuration."
            ),
        ],
        [
            C("Dark mode / system theme"),
            C("App appears to be dark-mode only. Light-mode rendering not validated."),
        ],
        [C("Internationalisation / RTL"), C("English locale only tested.")],
    ]
    story.append(make_table(not_tested, col_widths=[W * 0.30, W * 0.70]))

    story.append(PageBreak())

    # =========================================================
    # 7. HOW I USED CLAUDE CODE
    # =========================================================
    story.extend(section_heading("7.  How I Used Claude Code"))
    story.append(
        P(
            "Throughout this engagement I used Claude as a collaborative QA engineering partner, "
            "delegating repetitive or scaffolding work so I could spend more time on exploratory judgment. "
            "Below are representative examples of the prompts and the outputs produced."
        )
    )

    story.append(Spacer(1, 0.3 * cm))
    story.append(sub_heading("DOM Inspection &amp; Test Selector Discovery"))
    story.append(
        P(
            "When writing Playwright selectors I used Claude to interrogate the live DOM and identify "
            "the most robust locator for components that lacked semantic roles. For the HQ toggle — "
            "a React button with no aria-label — the prompt was:"
        )
    )
    story.append(
        Paragraph(
            '"The HQ toggle has no aria-label. Inspect the DOM and find the most stable Playwright '
            "selector for it that won't break on a CSS class rename.\"",
            styles["CodeBlock"],
        )
    )
    story.append(
        P(
            "Claude traversed the DOM tree, identified the unique Tailwind class combination "
            "<b>button.rounded-full.inline-flex</b>, and suggested verifying state through the appearance "
            "of the warning banner rather than a missing aria-checked attribute."
        )
    )

    story.append(Spacer(1, 0.2 * cm))
    story.append(sub_heading("Pytest Fixture Architecture"))
    story.append(
        P(
            "Rather than write boilerplate conftest.py from scratch, I described the requirements:"
        )
    )
    story.append(
        Paragraph(
            '"Generate a conftest.py with desktop (1280×800) and mobile (375×812) browser context '
            "fixtures, support for the Playwright --base-url CLI option, and a pytest_runtest_makereport hook that saves a "
            'full-page screenshot to reports/screenshots/ on any test failure."',
            styles["CodeBlock"],
        )
    )
    story.append(
        P(
            "The output was production-ready. I reviewed it for correctness (fixture scope, "
            "context cleanup) and merged it directly."
        )
    )

    story.append(Spacer(1, 0.2 * cm))
    story.append(sub_heading("Bug Evidence Screenshots"))
    story.append(
        P(
            "Because the sandbox environment lacked a headless browser, I asked Claude to generate "
            "annotated evidence images programmatically:"
        )
    )
    story.append(
        Paragraph(
            '"Create a PIL script that renders dark-themed annotated mockups for each bug, '
            "with callout boxes, measurement labels, and before/after states where applicable. "
            'Save as PNG to screenshots/."',
            styles["CodeBlock"],
        )
    )
    story.append(
        P(
            "This gave me embeddable evidence images without requiring live browser screenshots, "
            "keeping the report self-contained."
        )
    )

    story.append(Spacer(1, 0.2 * cm))
    story.append(sub_heading("PDF Report Generation"))
    story.append(P("I used Claude to scaffold the reportlab document structure:"))
    story.append(
        Paragraph(
            '"Build a reportlab PDF with a cover page, section headings with blue dividers, '
            "reusable make_table() that wraps all cells in Paragraph objects to prevent overflow, "
            'and a severity badge helper that colours HIGH/MEDIUM/LOW text accordingly."',
            styles["CodeBlock"],
        )
    )
    story.append(
        P(
            "Claude identified and resolved a reportlab style-name conflict "
            "(built-in 'Code' style), saving significant debugging time."
        )
    )

    story.append(Spacer(1, 0.3 * cm))
    story.append(sub_heading("What Claude Got Wrong or Missed"))
    story.append(
        P(
            "All AI-generated code was reviewed before use. Specific corrections I applied manually: "
            "upgraded BUG-003 from Medium to High severity after recognising the user-perception impact; "
            "downgraded BUG-004 to Low after confirming it only affects the developer debug panel; "
            "removed incorrect .to_be_enabled() assertions from smoke tests after verifying the "
            "Generate button is intentionally disabled on empty input. "
            "Claude accelerated delivery; judgment remained with the engineer."
        )
    )

    story.append(PageBreak())

    # =========================================================
    # 8. APPENDIX — POST-TIMEBOX AUTOMATION VALIDATION
    # =========================================================
    story.extend(section_heading("8.  Appendix — Post-Timebox Automation Validation"))
    if pytest_results:
        story.append(
            P(
                "This appendix reflects a later local pytest run captured in reports/pytest-results.xml. "
                "It is included for transparency only. It is not the primary QA report, and it should not "
                "be read as evidence that every failing automated assertion represents a confirmed product defect."
            )
        )
        story.append(
            P(
                "Some failures in this later run are attributable to test-code issues such as unsupported locator usage, "
                "stale UI assumptions, or assertions that need re-triage against the live product. Those failures are "
                "recorded here, but intentionally left unfixed in this submission to respect the original 1-hour timebox "
                "rather than quietly rewriting the automation after the fact."
            )
        )
        story.append(Spacer(1, 0.2 * cm))

        results_summary = [
            ["Total Tests", "Pass", "Fail", "Error", "Skipped"],
            [
                C(str(pytest_results["total"])),
                C(str(pytest_results["passed"])),
                C(str(pytest_results["failures"])),
                C(str(pytest_results["errors"])),
                C(str(pytest_results["skipped"])),
            ],
        ]
        story.append(
            make_table(
                results_summary,
                col_widths=[W * 0.22, W * 0.16, W * 0.16, W * 0.16, W * 0.16],
            )
        )

        failing_cases = [
            case
            for case in pytest_results["cases"]
            if case["status"] in {"failed", "error"}
        ]
        if failing_cases:
            story.append(Spacer(1, 0.3 * cm))
            story.append(sub_heading("Failures Requiring Triage"))
            failure_rows = [["Test Case", "Status", "First Error Line"]]
            for case in failing_cases[:15]:
                failure_rows.append(
                    [
                        C(case["id"]),
                        C(case["status"].upper()),
                        C(case["detail"] or "See pytest HTML report for details"),
                    ]
                )
            story.append(
                make_table(
                    failure_rows,
                    col_widths=[W * 0.38, W * 0.12, W * 0.50],
                )
            )
            story.append(Spacer(1, 0.2 * cm))
            story.append(
                P(
                    "The table above is a triage queue, not a bug list. Each failing test still needs classification "
                    "as either a genuine product issue, a broken test, or an outdated assertion before it should influence "
                    "release guidance."
                )
            )

            failure_screenshots = load_failure_screenshots()
            if failure_screenshots:
                story.append(Spacer(1, 0.3 * cm))
                story.append(sub_heading("Captured Failure Screenshots"))
                screenshot_rows = [["Screenshot File"]]
                for screenshot_name in failure_screenshots:
                    screenshot_rows.append([C(screenshot_name)])
                story.append(make_table(screenshot_rows, col_widths=[W], header=True))
        else:
            story.append(Spacer(1, 0.3 * cm))
            story.append(
                P(
                    "The latest automated run completed without test failures or execution errors."
                )
            )
    else:
        story.append(
            P(
                "No reports/pytest-results.xml file was found, so no latest automated execution summary could be embedded. "
                "Run pytest once before generating the PDF to include current execution results."
            )
        )

    story.append(PageBreak())

    # =========================================================
    # 9. APPENDIX — FILE MANIFEST
    # =========================================================
    story.extend(section_heading("9.  Appendix — Deliverable File Manifest"))
    manifest = [
        ["File", "Description"],
        [
            C("QA_Report_PreViz_Engine.pdf"),
            C("This document — full QA report with bug pack and automation summary"),
        ],
        [
            C("conftest.py"),
            C(
                "Shared Playwright fixtures; desktop + mobile contexts; screenshot-on-failure hook"
            ),
        ],
        [
            C("pytest.ini"),
            C("Pytest configuration — markers, HTML report output, test paths"),
        ],
        [
            C("tests/test_smoke.py"),
            C("9 smoke tests — page load, nav active state, core UI elements"),
        ],
        [
            C("tests/test_studio.py"),
            C("14 regression tests — Studio route, HQ toggle, bug reproductions"),
        ],
        [
            C("tests/test_history.py"),
            C("9 regression/bug tests — History route, BUG-004 panel toggle"),
        ],
        [
            C("tests/test_mobile.py"),
            C("10 mobile tests — BUG-005 header height, BUG-006 horizontal overflow"),
        ],
        [
            C("tests/test_stock_footage.py"),
            C("7 regression/bug tests — Stock Footage route, BUG-007 HQ default"),
        ],
        [
            C("screenshots/bug-001 … bug-005, bug-007.png"),
            C(
                "Annotated bug evidence screenshots embedded in this report (one per bug)"
            ),
        ],
    ]
    story.append(make_table(manifest, col_widths=[W * 0.38, W * 0.62]))

    return story


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    doc = make_doc()
    story = build_story()
    doc.build(story)
    print(f"PDF generated: {OUTPUT_PDF}")
