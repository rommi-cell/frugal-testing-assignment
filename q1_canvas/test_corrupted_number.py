import collections
import json
import os
import time

from playwright.sync_api import sync_playwright

PAGE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "canvas_page.html"))
WS_URL = "ws://localhost:8765"
CORRUPT_PRICE = "1e+7"


def test_frontend_silently_accepts_corrupted_price():
    pending = collections.deque()
    routes = []
    state = {"corrupted_sent": False}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        def handle_socket(ws_route):
            routes.append(ws_route)
            server = ws_route.connect_to_server()

            def rewrite(message):
                data = json.loads(message)
                if data.get("type") == "tick" and not state["corrupted_sent"]:
                    # Replace the first real tick with a malformed number string
                    data["price"] = CORRUPT_PRICE
                    state["corrupted_sent"] = True
                pending.append((time.monotonic(), json.dumps(data)))

            server.on_message(rewrite)

        page.route_web_socket(WS_URL, handle_socket)
        page.goto(f"file:///{PAGE_PATH}")

        # Main thread: forward queued messages, then give the page time to render
        deadline = time.monotonic() + 4
        while time.monotonic() < deadline:
            while pending:
                _, message = pending.popleft()
                routes[0].send(message)
            page.wait_for_timeout(20)

        accepted = page.evaluate("() => (window.acceptedPrices || []).map(String)")
        browser.close()

    print(f"Prices the page accepted: {accepted}")
    # Expected finding: the malformed value reached the page and was accepted
    assert CORRUPT_PRICE in accepted, (
        f"Corrupted value {CORRUPT_PRICE} was never accepted; page holds {accepted}"
    )