"""The form a version of cantus may have. In a module of its own, because a test module can be skipped as a whole."""

import re

_NUMBER = "(0|[1-9][0-9]*)"

# X.Y.Z, or X.Y.Z.devN while a version is being made. Match the whole text, with `fullmatch`.
VERSION_FORM = re.compile(rf"{_NUMBER}\.{_NUMBER}\.{_NUMBER}(\.dev{_NUMBER})?")
