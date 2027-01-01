"""Command-line interface."""

import argparse
import sqlite3
import sys
from collections.abc import Sequence

from app.config import get_settings
from app.schemas.assessment import ScoredJob
from app.schemas.preferences import SearchPreferences
from app.services.llm import create_llm
from app.services.loaders import DataFileError, load_preferences, load_resume
from app.services.ranking import rank_jobs
from app.services.report import format_job, format_scored_job
from app.services.score_store import ScoreStore
from app.services.search import SearchResult, find_jobs
from app.sources.http_client import create_client

DEFAULT_MAX_NEW = 10  # takes a few minutes on Groq's free plan


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command and return its exit code."""
    options = _build_parser().parse_args(arguments)
    try:
        return options.run(options)
    except DataFileError as error:
        _status(str(error))
    except sqlite3.Error as error:
        _status(f"Could not use the score database: {error}")
    return 1


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m app", description="Find jobs worth applying to."
    )
    commands = parser.add_subparsers(required=True, metavar="command")
    jobs = commands.add_parser("jobs", help="list open jobs that match your preferences")
    jobs.add_argument("--limit", type=_positive_int, help="show at most this many jobs")
    jobs.set_defaults(run=_list_jobs)

    rank = commands.add_parser("rank", help="score matching jobs with AI, best first")
    rank.add_argument("--limit", type=_positive_int, help="show at most this many jobs")
    rank.add_argument(
        "--max-new",
        type=_whole_number,
        default=DEFAULT_MAX_NEW,
        help="score at most this many new jobs, or 0 for saved scores only (default: %(default)s)",
    )
    rank.set_defaults(run=_rank_jobs)
    return parser


def _positive_int(text: str) -> int:
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def _whole_number(text: str) -> int:
    number = int(text)
    if number < 0:
        raise argparse.ArgumentTypeError("must be 0 or more")
    return number


def _list_jobs(options: argparse.Namespace) -> int:
    preferences = load_preferences(get_settings().preferences_path)
    result = _search(preferences)
    for job in result.jobs[: options.limit]:
        print(f"{format_job(job)}\n")
    return 1 if len(result.errors) == len(preferences.companies) else 0


def _rank_jobs(options: argparse.Namespace) -> int:
    settings = get_settings()
    resume = load_resume(settings.resume_path)
    preferences = load_preferences(settings.preferences_path)
    found = _search(preferences)

    def show_progress(scored: ScoredJob) -> None:
        _status(f"Scored {scored.job.title} at {scored.job.company}")

    with ScoreStore(settings.database_path) as store:
        ranking = rank_jobs(
            found.jobs,
            resume,
            settings.groq_model,
            store,
            lambda: create_llm(settings),
            options.max_new,
            show_progress,
        )

    for scored in ranking.scored[: options.limit]:
        print(f"{format_scored_job(scored)}\n")
    for key, problem in ranking.errors.items():
        _status(f"Could not score {key}: {problem}")
    if ranking.stop_reason:
        _status(f"Scoring stopped: {ranking.stop_reason}")
    if ranking.unscored:
        _status(f"Matching jobs not scored yet: {len(ranking.unscored)}. Run again to continue.")
    no_boards = len(found.errors) == len(preferences.companies)
    had_problem = ranking.stop_reason or ranking.errors or no_boards
    return 1 if had_problem and not ranking.scored else 0


def _search(preferences: SearchPreferences) -> SearchResult:
    _status(f"Checking {len(preferences.companies)} job boards...")
    with create_client() as client:
        result = find_jobs(client, preferences)
    for problem in result.errors.values():
        _status(f"Skipped a board: {problem}")
    _status(f"{len(result.jobs)} of {result.checked} open jobs match.")
    return result


def _status(message: str) -> None:
    """Print to stderr, so the job list can be saved to a file on its own."""
    print(message, file=sys.stderr)
