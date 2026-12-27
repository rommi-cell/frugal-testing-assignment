import time

import requests

for base in ["http://localhost:5001", "http://127.0.0.1:5001"]:
    start = time.monotonic()
    response = requests.post(f"{base}/transactions")
    elapsed_ms = (time.monotonic() - start) * 1000
    print(f"{base}: status {response.status_code}, {elapsed_ms:.1f} ms")