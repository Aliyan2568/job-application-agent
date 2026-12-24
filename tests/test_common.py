"""Tests for shared schema types."""

import pytest
from pydantic import ValidationError

from app.schemas.common import JobSource, NonEmptyStr, StrictModel


class Example(StrictModel):
    name: NonEmptyStr


def test_text_is_trimmed():
    assert Example(name="  Ada ").name == "Ada"


def test_blank_text_is_rejected():
    with pytest.raises(ValidationError):
        Example(name="   ")


def test_unknown_field_is_rejected():
    with pytest.raises(ValidationError):
        Example(name="Ada", nmae="typo")


def test_enum_values_are_plain_strings():
    assert f"{JobSource.LEVER}" == "lever"
