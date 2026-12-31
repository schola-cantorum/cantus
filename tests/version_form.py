"""The form a version of cantus may have. In a module of its own, because a test module can be skipped as a whole."""

import re

_NUMBER = "(0|[1-9][0-9]*)"
_FORM = re.compile(rf"{_NUMBER}\.{_NUMBER}\.{_NUMBER}(\.dev{_NUMBER})?")


def is_release_or_dev(version: str) -> bool:
    """`X.Y.Z`, or `X.Y.Z.devN` while a version is being made."""
    return _FORM.fullmatch(version) is not None
