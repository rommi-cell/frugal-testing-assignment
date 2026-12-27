import os

from playwright.sync_api import sync_playwright

from circuit_breaker import CircuitBreaker

PAGE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "canvas_page.html"))
SCHEDULED_DELAY_MS = 60

# Same browser-side chain as test_chained_actions.py (synthetic events, timed with performance.now())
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
            canvas.dispatchEvent(new MouseEvent("mousemove", opts(0)));
            const hover = performance.now();
            canvas.dispatchEvent(new MouseEvent("mousedown", opts(0)));
            canvas.dispatchEvent(new MouseEvent("mousemove", opts(15)));
            canvas.dispatchEvent(new MouseEvent("mouseup", opts(15)));
            canvas.dispatchEvent(new MouseEvent("click", opts(15)));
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


def test_chained_actions_run_through_breaker():
    breaker = CircuitBreaker(max_failures=3)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 800, "height": 600})
        page.goto(f"file:///{PAGE_PATH}")

        def attempt():
            return page.evaluate(CHAIN_SCRIPT, SCHEDULED_DELAY_MS)

        t = breaker.call(attempt)
        browser.close()

    response_ms = t["hover"] - t["stateAt"]
    print(f"Breaker-wrapped chain: state change -> hover {response_ms:.2f} ms; breaker failures: {breaker.failures}")

    assert breaker.failures == 0
    assert 30 <= response_ms <= 100, (
        f"First action {response_ms:.2f} ms after state change; required 30-100 ms"
    )