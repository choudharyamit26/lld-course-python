"""
Exceptions.

A subscriber raises RetryableException when trying again might help (a
timeout, a 503). Anything else is a permanent failure.
"""


class RetryableException(Exception):
    pass


class RetryLimitExceededException(Exception):
    pass


class EventNotFoundException(Exception):
    pass


class TopicNotFoundException(Exception):
    pass
