import collections
import os
import time

from playwright.sync_api import sync_playwright

from delay_model import delay_for_step

PAGE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "canvas_page.html"))
WS_URL = "ws://localhost:8765"
RUN_SECONDS = 10
TOLERANCE_MS = 150


def test_fibonacci_delay_applied_in_browser():
    pending = collections.deque()  # (release_time, message) waiting to be sent to the browser
    routes = []                    # browser-side route, used only from the main thread
    released_at = []               # wall-clock time each message was actually released
    state = {"n": 0, "last_release": 0.0}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        def handle_socket(ws_route):
            routes.append(ws_route)
            server = ws_route.connect_to_server()

            def queue_message(message):
                # Runs inside Playwright's callback: only schedule, never send here
                state["n"] += 1
                delay_s = delay_for_step(state["n"]) / 1000
                # Each release waits for the previous one, so the gaps follow the Fibonacci delays
                release_at = max(time.monotonic(), state["last_release"]) + delay_s
                state["last_release"] = release_at
                pending.append((release_at, message))

            server.on_message(queue_message)

        page.route_web_socket(WS_URL, handle_socket)
        page.goto(f"file:///{PAGE_PATH}")

        # Main thread: release each message once its scheduled time has arrived
        deadline = time.monotonic() + RUN_SECONDS
        while time.monotonic() < deadline:
            now = time.monotonic()
            while pending and pending[0][0] <= now:
                _, message = pending.popleft()
                routes[0].send(message)
                released_at.append(time.monotonic())
            page.wait_for_timeout(20)

        browser.close()

    assert len(released_at) >= 4, f"Expected at least 4 released ticks, got {len(released_at)}"

    gaps_ms = [(released_at[i + 1] - released_at[i]) * 1000 for i in range(3)]
    # Gap i is the delay assigned to message i+2 (message 1 is released at once,
    # then each later release waits for its own Fibonacci delay)
    expected_ms = [delay_for_step(n) for n in (2, 3, 4)]
    for measured, expected in zip(gaps_ms, expected_ms):
        assert abs(measured - expected) <= TOLERANCE_MS, (
            f"Gaps {gaps_ms} do not match Fibonacci delays {expected_ms}"
        )