import sys

import requests

from client_check import BASE, sign


def main():
    post = requests.post(f"{BASE}/transactions")
    transaction_id = post.headers["X-Transaction-Id"]

    body = b'{"amount": 500}'
    timestamp = "1700000000654321"

    # Correct signature for the body, but the body is changed after signing
    mac = sign(body, timestamp)
    tampered_body = b'{"amount": 99999}'

    headers = {
        "Content-Type": "application/json",
        "X-Timestamp": timestamp,
        "X-Frugal-Mac": mac,
    }
    put = requests.put(f"{BASE}/transactions/{transaction_id}", data=tampered_body, headers=headers)
    print("Tampered PUT status:", put.status_code, put.text)
    return 0 if put.status_code == 401 else 1


if __name__ == "__main__":
    sys.exit(main())