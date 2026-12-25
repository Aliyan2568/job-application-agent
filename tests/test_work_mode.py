"""Tests for work mode detection."""

import pytest

from app.schemas.common import WorkMode
from app.sources.work_mode import detect_work_mode, read_work_mode


@pytest.mark.parametrize(
    ("location", "expected"),
    [
        ("Remote - US", WorkMode.REMOTE),
        ("New York (HYBRID)", WorkMode.HYBRID),
        ("Hybrid, 2 days remote", WorkMode.HYBRID),
        ("Austin, On-site", WorkMode.ONSITE),
        ("San Francisco, CA", WorkMode.UNKNOWN),
        ("", WorkMode.UNKNOWN),
    ],
)
def test_detect_work_mode(location, expected):
    assert detect_work_mode(location) is expected


@pytest.mark.parametrize(
    ("label", "location", "expected"),
    [
        ("OnSite", "London", WorkMode.ONSITE),
        ("on-site", "London", WorkMode.ONSITE),
        ("hybrid", "Remote (Canada)", WorkMode.HYBRID),  # the label wins
        ("unspecified", "Remote - US", WorkMode.REMOTE),
        (None, "London", WorkMode.UNKNOWN),
    ],
)
def test_read_work_mode(label, location, expected):
    assert read_work_mode(label, location) is expected
