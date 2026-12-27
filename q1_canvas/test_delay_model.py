from delay_model import delay_for_step, fibonacci


def test_fibonacci_sequence_starts_correctly():
    assert [fibonacci(n) for n in range(1, 7)] == [1, 1, 2, 3, 5, 8]


def test_delays_follow_fibonacci_steps():
    assert delay_for_step(1) == 1000
    assert delay_for_step(2) == 1000
    assert delay_for_step(3) == 2000
    assert delay_for_step(4) == 3000
    assert delay_for_step(5) == 5000


def test_delay_is_capped_at_8000_ms():
    assert delay_for_step(6) == 8000
    assert delay_for_step(20) == 8000