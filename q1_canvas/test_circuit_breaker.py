import pytest

from circuit_breaker import CircuitBreaker, CircuitOpenError


def test_success_returns_value():
    breaker = CircuitBreaker(max_failures=3)
    assert breaker.call(lambda: 42) == 42


def test_trips_after_max_failures():
    breaker = CircuitBreaker(max_failures=2)

    def always_fails():
        raise RuntimeError("stale frame")

    for _ in range(2):
        with pytest.raises(RuntimeError):
            breaker.call(always_fails)

    with pytest.raises(CircuitOpenError):
        breaker.call(lambda: "should not run")


def test_success_resets_failure_count():
    breaker = CircuitBreaker(max_failures=2)

    def fail_once():
        raise RuntimeError("drift")

    with pytest.raises(RuntimeError):
        breaker.call(fail_once)
    breaker.call(lambda: "ok")
    assert breaker.failures == 0