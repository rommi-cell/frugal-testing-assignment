import os

from playwright.sync_api import sync_playwright

PAGE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "canvas_page.html"))

# Polls the canvas pixel every animation frame and resolves once it leaves the gray loading color
DETECT_SCRIPT = """
() => new Promise((resolve) => {
    const canvas = document.getElementById("ticker");
    const ctx = canvas.getContext("2d");
    const cx = Math.floor(canvas.width / 2);
    const cy = Math.floor(canvas.height / 2);

    function check() {
        const [r, g, b] = ctx.getImageData(cx, cy, 1, 1).data;
        const isGray = Math.abs(r - 128) < 10 && Math.abs(g - 128) < 10 && Math.abs(b - 128) < 10;
        if (!isGray) {
            resolve({ r, g, b });
        } else {
            requestAnimationFrame(check);
        }
    }
    requestAnimationFrame(check);
})
"""


def test_canvas_leaves_gray_loading_state():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(f"file:///{PAGE_PATH}")

        color = page.evaluate(DETECT_SCRIPT)

        assert color["g"] > color["r"], f"Expected green state, got {color}"
        browser.close()