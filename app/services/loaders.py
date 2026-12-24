"""Load and validate the user's JSON input files."""

from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from app.schemas.preferences import SearchPreferences
from app.schemas.resume import Resume

ModelT = TypeVar("ModelT", bound=BaseModel)


class DataFileError(Exception):
    """An input file is missing, unreadable, or invalid."""


def load_resume(path: Path) -> Resume:
    """Load a resume from a JSON file."""
    return _load(path, Resume)


def load_preferences(path: Path) -> SearchPreferences:
    """Load search preferences from a JSON file."""
    return _load(path, SearchPreferences)


def _load(path: Path, model: type[ModelT]) -> ModelT:
    try:
        # utf-8-sig also accepts the byte order mark some Windows editors add
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        raise DataFileError(f"Could not read {path}: {error}") from error

    try:
        return model.model_validate_json(text)
    except ValidationError as error:
        # List only the field and problem, so resume contents stay out of logs
        problems = "\n".join(
            f"  {'.'.join(map(str, item['loc'])) or 'file'}: {item['msg']}"
            for item in error.errors(include_input=False)
        )
        raise DataFileError(f"{path} is not valid:\n{problems}") from None
