CAP_MS = 8000
BASE_MS = 1000


def fibonacci(n):
    """Return the nth Fibonacci number, with fibonacci(1) = 1 and fibonacci(2) = 1."""
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def delay_for_step(step):
    """Return the delay in ms for a given step, capped at CAP_MS."""
    return min(BASE_MS * fibonacci(step), CAP_MS)