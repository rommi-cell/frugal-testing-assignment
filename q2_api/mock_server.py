import hashlib
import hmac
import time
import uuid

from flask import Flask, jsonify, request

app = Flask(__name__)

SECRET_SALT = b"frugal-test-salt"
SIGNING_KEY = b"frugal-signing-key"
REPLAY_WINDOW_SECONDS = 5

transactions = {}   # id -> body
seen_macs = {}      # mac -> time first accepted


def compute_mac(body: bytes, timestamp: str) -> str:
    """HMAC-SHA512 over body + timestamp + salt."""
    message = body + timestamp.encode() + SECRET_SALT
    return hmac.new(SIGNING_KEY, message, hashlib.sha512).hexdigest()


@app.route("/transactions", methods=["POST"])
def create_transaction():
    transaction_id = str(uuid.uuid4())
    transactions[transaction_id] = None
    response = jsonify({"status": "created"})
    response.status_code = 201
    response.headers["X-Transaction-Id"] = transaction_id
    return response


@app.route("/transactions/<transaction_id>", methods=["PUT"])
def update_transaction(transaction_id):
    if transaction_id not in transactions:
        return jsonify({"error": "not found"}), 404

    timestamp = request.headers.get("X-Timestamp", "")
    mac = request.headers.get("X-Frugal-Mac", "")
    body = request.get_data()

    expected = compute_mac(body, timestamp)
    if not hmac.compare_digest(mac, expected):
        return jsonify({"error": "invalid signature"}), 401

    if mac in seen_macs and time.time() - seen_macs[mac] <= REPLAY_WINDOW_SECONDS:
        return jsonify({"error": "replay detected"}), 409

    seen_macs[mac] = time.time()
    transactions[transaction_id] = body
    return jsonify({"status": "updated"}), 200


if __name__ == "__main__":
    app.run(host="localhost", port=5001)