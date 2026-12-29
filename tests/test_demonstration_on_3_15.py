"""Stage 8 of T-0072, for one run only: a test that fails on Python 3.15 and nowhere else.

It shows that such a failure turns its job red and does not block. The next commit removes this file.
"""

import sys


def test_that_fails_on_3_15_only() -> None:
    assert sys.version_info < (3, 15), "made to fail, see the docstring"
