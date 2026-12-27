"""Scaffold check only. No vision algorithm runs here."""

import sys


def test_pinned_core_runtime() -> None:
    assert sys.version_info[:3] == (3, 11, 18)
