class CircuitOpenError(Exception):
    """Raised when the breaker has tripped and no more attempts are allowed."""


class CircuitBreaker:
    def __init__(self, max_failures=3):
        self.max_failures = max_failures
        self.failures = 0

    @property
    def is_open(self):
        return self.failures >= self.max_failures

    def call(self, action):
        """Run action(); count failures; trip after max_failures in a row."""
        if self.is_open:
            raise CircuitOpenError(f"Circuit open after {self.failures} failures")
        try:
            result = action()
        except Exception:
            self.failures += 1
            raise
        self.failures = 0  # a success resets the count
        return result