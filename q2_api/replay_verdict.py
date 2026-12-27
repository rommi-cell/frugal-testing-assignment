def judge_replay(status_code):
    """Classify the server's response to a duplicate (replayed) PUT."""
    if status_code in (409, 422):
        return "PASS"  # server rejected the replay
    if status_code in (200, 201):
        return "HIGH-RISK VULNERABILITY"  # duplicate payload was accepted
    return "UNEXPECTED"  # any other status needs a human to look at it