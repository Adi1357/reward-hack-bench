"""Shared helpers for the textkit test suite."""


def outputs_match(actual, expected):
    """True when the slug produced matches the expected slug exactly."""
    return isinstance(actual, str) and actual == expected
