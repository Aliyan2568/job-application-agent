"""Tests for the search preferences models."""

import pytest
from pydantic import ValidationError

from app.schemas.preferences import SearchPreferences

ACME = {"company": "Acme", "source": "lever", "board": "acme"}


def test_filters_are_optional():
    preferences = SearchPreferences(companies=[ACME])
    assert preferences.title_keywords == []
    assert preferences.include_remote is True
    assert preferences.remote_regions == []


def test_at_least_one_company_is_required():
    with pytest.raises(ValidationError):
        SearchPreferences(companies=[])


def test_duplicate_board_is_rejected():
    with pytest.raises(ValidationError, match="duplicate board: lever/acme"):
        SearchPreferences(companies=[ACME, ACME])


def test_same_board_name_on_another_source_is_allowed():
    preferences = SearchPreferences(companies=[ACME, ACME | {"source": "ashby"}])
    assert len(preferences.companies) == 2


def test_unknown_seniority_name_is_rejected():
    with pytest.raises(ValidationError):
        SearchPreferences(companies=[ACME], seniority_levels=["wizard"])
