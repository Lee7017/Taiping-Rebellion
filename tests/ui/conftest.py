"""Shared isolated Chromium sessions and condition-based UI waits."""
from pathlib import Path
import shutil
import pytest
from playwright.sync_api import sync_playwright

@pytest.fixture(scope="session")
def root():
    return Path(__file__).resolve().parents[2]

@pytest.fixture(scope="session")
def out(root):
    path = root / "ui-screenshots"
    path.mkdir(exist_ok=True)
    return path

@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        chrome = shutil.which("google-chrome") or shutil.which("chromium")
        kwargs = {"executable_path": chrome} if chrome else {}
        instance = p.chromium.launch(headless=True, args=["--no-sandbox"], **kwargs)
        try:
            yield instance
        finally:
            instance.close()

@pytest.fixture(autouse=True)
def close_contexts(browser):
    # Each parameterized scenario gets a fresh browser context, even on failure.
    yield
    for context in browser.contexts:
        context.close()

@pytest.fixture
def errors():
    captured = []
    yield captured
    assert not captured, captured

@pytest.fixture
def settle_page():
    """Wait for finite CSS/WAAPI animations, fonts and scroll positions to settle."""
    def settle(page):
        page.evaluate("window.__atlasTestIdle = {frames: 0, scroll: null}")
        page.wait_for_function("""() => {
            const state = window.__atlasTestIdle;
            const active = document.getAnimations().some(a => {
                const end = a.effect?.getComputedTiming().endTime;
                return Number.isFinite(end) && (a.pending || a.playState === 'running');
            });
            const reader = document.getElementById('slReader');
            const scroll = [scrollX, scrollY, reader?.scrollLeft || 0, reader?.scrollTop || 0].join(',');
            const stable = state.scroll === scroll;
            state.scroll = scroll;
            state.frames = !active && stable && document.fonts.status === 'loaded' ? state.frames + 1 : 0;
            return state.frames >= 3;
        }""", polling="raf", timeout=5000)
    return settle
