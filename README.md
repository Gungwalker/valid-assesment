# Pre-Viz Engine — QA Automation Suite

Playwright + Python regression and smoke tests for
**https://previz-engine-m1mm9ayva-valid.vercel.app/**

---

## Stack

| Tool | Version | Purpose |
|------|---------|---------|
| Python | ≥ 3.10 | Runtime |
| Playwright | 1.50 | Browser automation |
| pytest | 8.3 | Test runner |
| pytest-playwright | 0.6 | Playwright fixtures |
| pytest-html | 4.1 | HTML report generation |

---

## Setup

### 1. Clone / unzip the project

```bash
# If delivered as a zip:
unzip valid-qa.zip && cd valid-qa

# If already a folder:
cd valid-qa
```

### 2. Create a virtual environment (recommended)

```bash
py -m venv .venv                   # Windows
python3 -m venv .venv              # macOS / Linux
source .venv/bin/activate        # macOS / Linux
.\.venv\Scripts\Activate.ps1    # Windows PowerShell
```

### 3. Install Python dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Install Playwright browsers

```bash
playwright install chromium
# Optional — also install Firefox and WebKit:
# playwright install
```

---

## Running the tests

### Full suite (all browsers default to Chromium)

```bash
pytest
```

### Smoke tests only (fast — ideal for CI on every deploy)

```bash
pytest -m smoke
```

### Regression suite

```bash
pytest -m regression
```

### Mobile viewport tests

```bash
pytest -m mobile
```

### Known-bug tests (documented failures — expected to fail until fixed)

```bash
pytest -m bug
```

### Run against a different environment

```bash
pytest --base-url https://previz-engine-m1mm9ayva-valid.vercel.app/
```

### Run with headed browser (useful for debugging)

```bash
pytest --headed
```

### Run with slow-motion (500 ms between actions)

```bash
pytest --headed --slowmo 500
```

### Run on Firefox or WebKit

```bash
pytest --browser firefox
pytest --browser webkit
```

---

## HTML report

After any run, open the generated report:

```bash
open reports/report.html        # macOS
start reports/report.html       # Windows
xdg-open reports/report.html    # Linux
```

---

## Project structure

```
valid-qa/
├── conftest.py                  # Shared fixtures (page, mobile_page, URLs)
├── pytest.ini                   # Runner config + custom markers
├── requirements.txt
├── README.md
└── tests/
    ├── test_smoke.py            # Fast smoke checks — all pages + core elements
    ├── test_studio.py           # Studio page — prompt, options, generate button
    ├── test_history.py          # History page — debug panel, tab switching
    ├── test_stock_footage.py    # Stock Footage page — script input, settings
    ├── test_navigation.py       # Routing between pages, active nav state
    └── test_mobile.py           # Mobile viewport (375×812) — layout & overlap
```

---

## Test markers

| Marker | Description |
|--------|-------------|
| `smoke` | Fast sanity checks — run on every deploy |
| `regression` | Full functional regression |
| `mobile` | Mobile viewport tests |
| `bug` | Tests that document known bugs (expected to fail) |

---

## Assumptions & trade-offs

- **No auth / API credentials** — tests cover UI state only and do not trigger real video generation (which requires a Sora API key). Generation flow is verified up to button click and request interception.
- **Cookie Debug Info panel** — assumed to be a developer tool, not a user-facing feature. Tests document current (broken) hide/show behaviour as `@pytest.mark.bug`.
- **Progress bar** — not tested with automation because it requires a live generation job. This behaviour is documented in the QA report as a manual finding (BUG-003).
- **Console cookie errors** — verified manually (BUG-002); not automated because Playwright's `page.on("console")` captures client-side logs but cookie rejection happens at the browser network layer and is more reliably caught via manual DevTools inspection or a dedicated HTTP proxy test.
- **Chromium only by default** — the suite runs on Chromium out of the box. Firefox and WebKit require additional `playwright install` steps and are not part of the default CI run.

## Assessment note

This repo is the automation deliverable for a 1-hour QA assessment. The PDF report is the primary assessment artifact and explains what was tested, why, what was intentionally not tested, the bug pack, and the release recommendation.

The automated suite here is intentionally a timeboxed automation slice rather than a fully hardened regression pack. A later rerun may show some failing tests caused by broken selectors or stale assertions rather than confirmed product defects. Those failures are noted transparently and were not retroactively fixed in order to preserve the integrity of the original timeboxed submission.

---

## What to automate next (given more time)

1. **Progress bar end-to-end** — Mock the Sora API with `page.route()` to return a fixture response and assert the progress bar reaches 100% and a video card appears.
2. **Cookie consent / Mixpanel opt-out** — Verify the analytics opt-out flow resolves the console errors (BUG-002).
3. **History persistence** — Seed localStorage or the backend with a known generation ID and assert it appears under "Your Videos".
4. **Accessibility scan** — Integrate `axe-playwright` to run automated WCAG 2.1 AA checks on each page.
5. **Visual regression** — Add `playwright-screenshot` baseline comparisons for the Studio layout at 1280 px and 375 px.
6. **Cross-browser smoke run** — Add a GitHub Actions matrix over `chromium | firefox | webkit`.

---

## How I Used Claude Code

See the QA report PDF for the full "How I used Claude" section.

**Quick summary:**
- Prompted Claude to explore the live URL, read the DOM tree, and map all interactive elements before writing a single test.
- Used Claude to generate the full test scaffolding (conftest, fixtures, markers) from the observed selectors and the manually found bugs.
- Verified each test by reviewing selector accuracy against the live `read_page` accessibility tree output.
- Corrected Claude's initial `get_by_label("Script Text")` selector after confirming the actual label text via DOM inspection.
