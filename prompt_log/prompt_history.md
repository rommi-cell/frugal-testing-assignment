# Prompt History: Frugal Testing Assignment

Record of the AI prompts I used, the results, and the errors I fixed.
Prompts are summarised from my chat with Claude. Exact wording is in the chat history.

## Session 1: Planning and setup
- Tool used: Claude
- Task: Read the assignment PDF and create a task checklist
- Key prompt: Asked Claude to read the full assignment and list all deliverables, then recommend a beginner-friendly stack
- Result: Checklist and stack recommendation (Python, Playwright, pytest, websockets, Flask, requests)
- Errors and fixes: None yet

## Steps 1 to 6: VS Code and environment setup
- Tool used: Claude
- Prompts used:
  - Steps 1 to 3: asked for step-by-step VS Code setup, Python check, and virtual environment creation
  - Step 4: asked for the install command for Playwright, pytest, websockets, Flask and requests
  - Steps 5 to 6: asked for the folder structure and a prompt history file
- Result:
  - Python 3.11.9 confirmed
  - Virtual environment created and activated
  - All five packages installed, Chromium downloaded
  - Folder structure and prompt_history.md created
- Errors and fixes:
  - PowerShell blocked scripts; fixed with Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
  - VS Code was in Restricted Mode; fixed by trusting the folder

## Steps 7 to 10: Browser, WebSocket and Canvas Detection
- Tool used: Claude
- Prompts used:
  - Step 7: asked for a Playwright smoke test to confirm pytest and headless Chromium work
  - Step 8: asked for a local WebSocket server that sends a price tick
  - Step 9: asked for an HTML canvas page that turns from gray to green on the first tick
  - Step 10: asked for a pixel-based detector that waits for the gray color to change
- Result:
  - Smoke test: 1 passed
  - WebSocket server: running on ws://localhost:8765
  - Canvas page: turned green and showed live prices in Chrome
  - Pixel detector: 1 passed
- Errors and fixes:
  - Ctrl+C in the server terminal printed a KeyboardInterrupt traceback. This is normal when stopping the server.
  - Port 8765 was already in use when a second server was started (OSError 10048). Fixed by using the original server window instead of starting a second copy.

## Steps 11 to 12: Fibonacci delay model
- Tool used: Claude
- Prompts used:
  - Step 11: asked for a Fibonacci delay function capped at 8000 ms, with tests
  - Step 12: asked to run the whole q1_canvas folder
- Result:
  - Delay model tests: 3 passed
  - Full q1_canvas run: 5 passed
- Errors and fixes:
  - Second server launch failed with the same port error. Fixed by keeping one server window open.

## Step 13: Server-side delay
- Tool used: Claude
- Prompts used: asked to apply the Fibonacci delay to the WebSocket server messages
- Result: pytest q1_canvas passed after the server was restarted
- Errors and fixes:
  - pytest hung for 63 seconds because the server was not running. Fixed by starting the server in its own terminal first.
  - The shell showed a >> prompt because the command was entered on two lines. Fixed by retyping the command and pressing Ctrl + C once.

## Step 14: Browser-side WebSocket interception
- Tool used: Claude
- Prompts used:
  - Asked to replace the server-side delay with browser-side interception using Playwright
  - Asked to fix the test that hung because it called Playwright from a timer thread
  - Asked to correct the expected gap values after the first run failed
- Result: test_ws_interception.py passed. Release gaps matched the Fibonacci delays within 150 ms.
- Errors and fixes:
  - threading.Timer approach hung the test. Replaced with a main-thread release queue.
  - First gap check failed (500 ms instead of 1000 ms) because the delay started from arrival, not release. Fixed by scheduling each release after the previous one.
  - Expected values were wrong by one message. Fixed by using delay_for_step(2), (3), (4).

## Step 15: Chained actions timing
- Tool used: Claude
- Prompts used:
  - Asked for hover, drag 15 px and click, timed after the canvas state change
  - Asked for a browser-timed version using performance.now()
  - Asked for a 60 ms scheduled delay to meet the 30 to 100 ms window
- Result:
  - Real Playwright mouse input: 172.0 ms (did not meet 30 to 100 ms)
  - Browser-timed synthetic events: 62.80 ms (passed)
- Errors and fixes:
  - The first version failed at 172 ms. It was marked xfail as a recorded limitation.
  - The browser-timed version fired at 0.40 ms because no delay was implemented. Fixed by adding a 60 ms scheduled delay.

## Step 16: Corrupted-number test
- Tool used: Claude
- Prompts used: asked for a test that injects 1e+7 through the WebSocket stream and checks what the page accepts
- Result: the page accepted 1e+7. Test passed as a finding.
- Errors and fixes:
  - The first version read only the final value and failed (104.2). Fixed by recording every accepted price in window.acceptedPrices.

## Steps 17 to 18: Circuit breaker
- Tool used: Claude
- Prompts used:
  - Asked for a circuit breaker class with tests
  - Asked to wrap the 60 ms chain in the breaker
- Result:
  - Circuit breaker tests: 3 passed
  - Breaker-wrapped chain: 60.60 ms, breaker failures 0, passed
- Errors and fixes:
  - Breaker failure injection in the integrated chain has not been demonstrated yet.

## Q2 steps 1 to 8: Mock API and replay testing
- Tool used: Claude
- Prompts used:
  - Asked for a Flask mock server with POST, signed PUT and replay rejection
  - Asked for client scripts to test a valid PUT, a tampered PUT, and a replay
  - Asked for a timing check to compare localhost and 127.0.0.1
  - Asked for a verdict function and its tests
- Result:
  - POST returned 201 with a transaction ID
  - Signed PUT returned 200
  - Tampered PUT returned 401
  - Replay returned 409, measured at 0.0 ms over 127.0.0.1
  - Verdict tests: 3 passed
- Errors and fixes:
  - Replay round trip measured about 2047 ms. Diagnosed as localhost resolving to IPv6 first on Windows. Fixed by using 127.0.0.1.
  - The live high-risk alert path was not triggered, because the server correctly rejects replays. Recorded as a limitation.
  - Server rejects replays within 5 seconds, which is stricter than the 150 ms requirement.

## Limitations to record
- Q1 chained-action timing from real input (172 ms) does not meet 30 to 100 ms. Browser-timed results are synthetic events only.
- The canvas page has no mouse handlers, so it does not react to the synthetic events.
- Circuit breaker failure injection in the integrated chain is not demonstrated.
- Q2 keys are hard-coded for a local test, and the replay window is stricter than the assignment's 150 ms.
- All results come from one Windows machine using headless Chromium.