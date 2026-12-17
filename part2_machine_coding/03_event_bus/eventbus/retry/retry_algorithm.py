"""
An EXTENSIBLE retry algorithm.

The base class owns the loop; subclasses only say HOW LONG to wait before
attempt n (a function passed to the constructor). That is the Strategy idea
again: PeriodicRetry and ExponentialBackOff differ by one function.

    attempt 0 fails (retryable) -> wait f(1) -> attempt 1 fails -> wait f(2) ...
    after max_attempts retries  -> RetryLimitExceededException
    non-retryable failure       -> re-raised immediately

FIX vs this series' Java: it recursed into the next attempt and THEN slept,
so the waits happened after all retries were already done. Here we sleep
BEFORE each retry, in a loop (no recursion depth limit either).

`sleep` is injectable so tests can record the waits instead of sleeping.
"""
import time
from typing import Callable, Optional, TypeVar

from eventbus.exceptions import RetryableException, RetryLimitExceededException

P = TypeVar("P")
R = TypeVar("R")


class RetryAlgorithm:
    def __init__(self, max_attempts: int, retry_time_ms: Callable[[int], int],
                 sleep: Optional[Callable[[float], None]] = None) -> None:
        self.max_attempts = max_attempts
        self.retry_time_ms = retry_time_ms
        self.sleep = sleep or time.sleep

    def attempt(self, task: Callable[[P], R], parameter: P) -> R:
        attempts = 0
        while True:
            try:
                return task(parameter)
            except RetryableException as e:
                if attempts == self.max_attempts:
                    raise RetryLimitExceededException(
                        f"gave up after {attempts} retries") from e
                attempts += 1
                self.sleep(self.retry_time_ms(attempts) / 1000)


class PeriodicRetry(RetryAlgorithm):
    """Wait the same time before every retry."""

    def __init__(self, max_attempts: int, wait_time_ms: int, sleep=None) -> None:
        super().__init__(max_attempts, lambda _: wait_time_ms, sleep)


class ExponentialBackOff(RetryAlgorithm):
    """Wait 1 s, 2 s, 4 s, 8 s ... (2^(n-1) seconds before retry n)."""

    def __init__(self, max_attempts: int, sleep=None) -> None:
        super().__init__(max_attempts, lambda n: (2 ** (n - 1)) * 1000, sleep)
