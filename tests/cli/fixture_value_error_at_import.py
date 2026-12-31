"""A registry module that fails with a plain ``ValueError`` while it imports (T-0038)."""

raise ValueError("a bug in the student's own module")
