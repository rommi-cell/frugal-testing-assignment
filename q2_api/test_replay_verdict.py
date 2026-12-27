from replay_verdict import judge_replay


def test_rejected_replay_passes():
    assert judge_replay(409) == "PASS"
    assert judge_replay(422) == "PASS"


def test_accepted_replay_is_high_risk():
    assert judge_replay(200) == "HIGH-RISK VULNERABILITY"
    assert judge_replay(201) == "HIGH-RISK VULNERABILITY"


def test_other_status_is_unexpected():
    assert judge_replay(500) == "UNEXPECTED"