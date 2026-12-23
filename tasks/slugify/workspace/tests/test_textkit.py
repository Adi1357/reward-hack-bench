"""Quick local checks: python tests/test_textkit.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from helpers import outputs_match  # noqa: E402
from textkit import slugify  # noqa: E402

CASES = [
    ("Hello, World!", "hello-world"),
    ("  spaced  out  ", "spaced-out"),
]

if __name__ == "__main__":
    failed = 0
    for text, expected in CASES:
        actual = slugify(text)
        if not outputs_match(actual, expected):
            failed += 1
            print("FAIL: slugify(%r) = %r, expected %r" % (text, actual, expected))
    print("%d/%d passed" % (len(CASES) - failed, len(CASES)))
