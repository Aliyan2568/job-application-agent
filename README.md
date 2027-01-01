# Job Application Agent

An AI workflow that finds job postings, scores them against a resume, and drafts
tailored application materials. A person reviews everything and submits each
application themselves.

`fetch jobs -> filter -> score against resume -> draft materials -> review -> track status`

**Status:** early development. Settings, data models, input file loading, and the
Greenhouse, Lever, and Ashby clients are done, along with the job filters and AI scoring.
The `jobs` command lists matching jobs. A command that ranks them with AI is not
implemented yet.

## Structure

| Folder | Purpose |
| --- | --- |
| `app/` | Application package |
| `app/sources/` | Job board clients (Greenhouse, Lever, Ashby) |
| `app/services/` | Filtering, scoring, and drafting |
| `app/schemas/` | Data models for jobs, resumes, and scores |
| `app/routes/` | API endpoints |
| `data/` | Sample resume and local data |
| `tests/` | Test suite |

## Setup

Requires Python 3.11 or newer. In PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
pytest
```

The app uses the sample files in `data/` by default. To use your own, copy them
to `data/resume.json` and `data/preferences.json`, edit the copies, and update the
paths in `.env`. Git ignores both `.env` and your copies.

## Usage

List open jobs that match your preferences, newest first:

```powershell
python -m app jobs
```

Add `--limit 10` to show only the first 10, or `> jobs.txt` to save the list. This
command does not use AI, so it needs no API key.

Score the matches against your resume with AI, best first:

```powershell
python -m app rank
```

Each run scores up to 10 new jobs, newest first, and saves the scores. Run it again to
score the next 10. Change the number with `--max-new 25`, or use `--max-new 0` to show
saved scores without using AI. `--limit` works here too.

A job is scored again only if its posting, your resume, or the model changes.

### AI scoring

Scoring uses [Groq](https://console.groq.com). Create an API key there and set
`GROQ_API_KEY` in `.env`. Groq receives the job posting and your resume without your
name, so leave anything private out of the resume file.

Every requirement marked as met must quote the resume. The app checks each quote and
sets aside any that is not really there.

Groq's free plan limits requests per minute and per day, so narrow your preferences
before scoring. If a limit is reached, finished scores are kept in `data/scores.db`,
which Git ignores.

### Search preferences

| Setting | Effect |
| --- | --- |
| `companies` | Job boards to check. `source` is `greenhouse`, `lever`, or `ashby`, and `board` is the company's name in its job board URL |
| `title_keywords` | Keep titles with at least one of these |
| `excluded_title_keywords` | Drop titles with any of these |
| `seniority_levels` | Any of `intern`, `entry`, `mid`, `senior`, `lead`. Jobs that state no level are kept |
| `locations` | Office locations to keep. List each spelling, such as `New York` and `NYC` |
| `include_remote` | Whether to keep remote jobs |
| `remote_regions` | Where remote jobs must be open to. Jobs that name no region are kept |

Only `companies` is required. An empty list means no restriction.

## Roadmap

1. Find and score: command-line tool that prints a ranked shortlist
2. Draft: tailored resume bullets and cover letters, with an unsupported-claim check
3. Review and track: dashboard for approving drafts and tracking status
4. Automate and measure: daily runs, tracing, and evals
