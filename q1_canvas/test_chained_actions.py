import os

from playwright.sync_api import sync_playwright

PAGE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "canvas_page.html"))

# Required window (from the assignment): fire the chain 30-100 ms after the state change.
# We schedule at 60 ms, the middle of that window, using a browser-side timer.
SCHEDULED_DELAY_MS = 60

# All timestamps are taken in the browser with performance.now().
CHAIN_SCRIPT = """
(delayMs) => new Promise((resolve) => {
    const canvas = document.getElementById("ticker");
    const ctx = canvas.getContext("2d");
    const cx = Math.floor(canvas.width / 2);
    const cy = Math.floor(canvas.height / 2);
    const rect = canvas.getBoundingClientRect();
    const x = rect.left + rect.width / 2;
    const y = rect.top + rect.height / 2;

    function fire(stateAt) {
        setTimeout(() => {
            const opts = (dx) => ({ clientX: x + dx, clientY: y, bubbles: true });
            canvas.dispatchEvent(new MouseEvent("mousemove", opts(0)));   // hover
            const hover = performance.now();
            canvas.dispatchEvent(new MouseEvent("mousedown", opts(0)));   // drag start
            canvas.dispatchEvent(new MouseEvent("mousemove", opts(15)));  // drag 15 px on X
            canvas.dispatchEvent(new MouseEvent("mouseup", opts(15)));
            canvas.dispatchEvent(new MouseEvent("click", opts(15)));      // click
            const click = performance.now();
            resolve({ stateAt, hover, click });
        }, delayMs);
    }

    function check() {
        const [r, g, b] = ctx.getImageData(cx, cy, 1, 1).data;
        const isGray = Math.abs(r - 128) < 10 && Math.abs(g - 128) < 10 && Math.abs(b - 128) < 10;
        if (!isGray) { fire(performance.now()); }
        else { requestAnimationFrame(check); }
    }
    requestAnimationFrame(check);
})
"""


def test_chained_actions_fire_within_30_to_100_ms_of_state_change():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 800, "height": 600})
        page.goto(f"file:///{PAGE_PATH}")
        t = page.evaluate(CHAIN_SCRIPT, SCHEDULED_DELAY_MS)
        browser.close()

    response_ms = t["hover"] - t["stateAt"]
    chain_ms = t["click"] - t["hover"]
    print(f"State change -> hover: {response_ms:.2f} ms; hover -> click chain: {chain_ms:.2f} ms")

    assert 30 <= response_ms <= 100, (
        f"First action {response_ms:.2f} ms after state change; required 30-100 ms"
    )