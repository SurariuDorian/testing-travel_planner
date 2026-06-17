"""
Pytest configuration and fixtures for Travel Planner tests.
"""
import pytest
from pathlib import Path
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext


@pytest.fixture(scope="session")
def browser():
    """Create a browser instance for the session."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        yield browser
        browser.close()


@pytest.fixture
def page(browser):
    """Create a new page with trace, video, and screenshot on failure."""
    context = browser.new_context(
        record_video_dir="test_videos",
        record_har_path="test_artifacts/har.json"
    )

    # Start trace for debugging
    context.tracing.start(screenshots=True, snapshots=True)

    page = context.new_page()

    # Navigate to local HTML file
    page.goto(f"file://{Path(__file__).parent.absolute()}/index.html")

    yield page

    # Stop tracing
    trace_path = f"test_artifacts/trace-{id(page)}.zip"
    context.tracing.stop(path=trace_path)

    context.close()


@pytest.fixture(autouse=True)
def ensure_video_dir():
    """Ensure video and artifacts directories exist."""
    Path("test_videos").mkdir(exist_ok=True)
    Path("test_artifacts").mkdir(exist_ok=True)
