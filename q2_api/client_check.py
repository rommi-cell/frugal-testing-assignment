import hashlib
import hmac
import sys

import requests

BASE = "http://localhost:5001"
SIGNING_KEY = b"frugal-signing-key"
SECRET_SALT = b"frugal-test-salt"


def sign(body: bytes, timestamp: str) -> str:
    message = body + timestamp.encode() + SECRET_SALT
    return hmac.new(SIGNING_KEY, message, hashlib.sha512).hexdigest()


def main():
    # Step A: create a transaction
    post = requests.post(f"{BASE}/transactions")
    transaction_id = post.headers["X-Transaction-Id"]
    print("POST status:", post.status_code, "id:", transaction_id)

    # Step B: build a signed PUT
    body = b'{"amount": 500}'
    timestamp = "1700000000123456"  # microsecond-style timestamp for this test
    mac = sign(body, timestamp)

    headers = {
        "Content-Type": "application/json",
        "X-Timestamp": timestamp,
        "X-Frugal-Mac": mac,
    }
    put = requests.put(f"{BASE}/transactions/{transaction_id}", data=body, headers=headers)
    print("PUT status:", put.status_code, put.text)
    return 0 if put.status_code == 200 else 1


if __name__ == "__main__":
    sys.exit(main())