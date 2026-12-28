"""Tests for splitting job locations."""

import pytest

from app.services.locations import split_location


@pytest.mark.parametrize(
    ("location", "office", "remote"),
    [
        ("San Francisco, CA", ["San Francisco", "CA"], []),
        ("SF, NYC, US-Remote", ["SF", "NYC"], ["US-Remote"]),
        ("New York; Remote (Canada)", ["New York"], ["Remote (Canada)"]),
        ("Seattle and Remote", ["Seattle"], ["Remote"]),
        ("Berlin or Remote", ["Berlin"], ["Remote"]),
        ("Portland, OR", ["Portland", "OR"], []),
        ("", [], []),
    ],
)
def test_split_location(location, office, remote):
    assert split_location(location) == (office, remote)
