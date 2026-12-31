"""Command-line interface."""

import argparse
import sys
from collections.abc import Sequence

from app.config import get_settings
from app.services.loaders import DataFileError, load_preferences
from app.services.report import format_job
from app.services.search import find_jobs
from app.sources.http_client import create_client


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command and return its exit code."""
    options = _build_parser().parse_args(arguments)
    try:
        return options.run(options)
    except DataFileError as error:
        print(error, file=sys.stderr)
        return 1


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m app", description="Find jobs worth applying to."
    )
    commands = parser.add_subparsers(required=True, metavar="command")
    jobs = commands.add_parser("jobs", help="list open jobs that match your preferences")
    jobs.add_argument("--limit", type=_positive_int, help="show at most this many jobs")
    jobs.set_defaults(run=_list_jobs)
    return parser


def _positive_int(text: str) -> int:
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def _list_jobs(options: argparse.Namespace) -> int:
    preferences = load_preferences(get_settings().preferences_path)
    # Status messages go to stderr, so the job list can be saved to a file
    print(f"Checking {len(preferences.companies)} job boards...", file=sys.stderr)
    with create_client() as client:
        result = find_jobs(client, preferences)

    for job in result.jobs[: options.limit]:
        print(f"{format_job(job)}\n")
    for problem in result.errors.values():
        print(f"Skipped a board: {problem}", file=sys.stderr)
    print(f"{len(result.jobs)} of {result.checked} open jobs match.", file=sys.stderr)
    return 1 if len(result.errors) == len(preferences.companies) else 0
