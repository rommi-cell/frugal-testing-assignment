import sys
import time

import requests

from client_check import sign

BASE = "http://127.0.0.1:5001"


def main():
    session = requests.Session()
    post = session.post(f"{BASE}/transactions")
    transaction_id = post.headers["X-Transaction-Id"]

    body = b'{"amount": 500}'
    timestamp = "1700000000888888"
    mac = sign(body, timestamp)
    headers = {
        "Content-Type": "application/json",
        "X-Timestamp": timestamp,
        "X-Frugal-Mac": mac,
    }
    url = f"{BASE}/transactions/{transaction_id}"

    first = session.put(url, data=body, headers=headers)
    t0 = time.monotonic()
    second = session.put(url, data=body, headers=headers)
    t1 = time.monotonic()

    gap_ms = (t1 - t0) * 1000
    print("First PUT:", first.status_code, first.text)
    print(f"Replay PUT: {second.status_code} {second.text}")
    print(f"Measured round trip of replay request: {gap_ms:.1f} ms")

    if second.status_code in (200, 201):
        print("HIGH-RISK VULNERABILITY: duplicate payload was accepted")
        return 1
    return 0 if second.status_code in (409, 422) else 1


if __name__ == "__main__":
    sys.exit(main())