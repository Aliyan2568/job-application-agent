# Job Application Agent

An AI workflow that finds job postings, scores them against a resume, and drafts
tailored application materials. A person reviews everything and submits each
application themselves.

`fetch jobs -> filter -> score against resume -> draft materials -> review -> track status`

**Status:** project skeleton. No features are implemented yet.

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

## Roadmap

1. Find and score: command-line tool that prints a ranked shortlist
2. Draft: tailored resume bullets and cover letters, with an unsupported-claim check
3. Review and track: dashboard for approving drafts and tracking status
4. Automate and measure: daily runs, tracing, and evals
