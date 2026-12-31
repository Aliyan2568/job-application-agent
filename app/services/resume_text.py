"""Write a resume as plain text for the language model."""

from datetime import date

from app.schemas.resume import Resume


def resume_to_text(resume: Resume) -> str:
    """Return the resume with one fact per line, leaving out the applicant's name."""
    lines = []
    if resume.summary:
        lines.append(f"Summary: {resume.summary}")
    lines.append(f"Skills: {', '.join(resume.skills)}")
    for job in resume.experience:
        dates = f"{_month(job.start_date)} to {_month(job.end_date)}"
        lines.append(f"Experience: {job.title} at {job.company} ({dates})")
        lines += [f"- {bullet}" for bullet in job.bullets]
    for project in resume.projects:
        technologies = f" ({', '.join(project.technologies)})" if project.technologies else ""
        lines.append(f"Project: {project.name}{technologies}")
        lines += [f"- {bullet}" for bullet in project.bullets]
    for education in resume.education:
        year = f" ({education.graduation_year})" if education.graduation_year else ""
        lines.append(f"Education: {education.degree}, {education.school}{year}")
    return "\n".join(lines)


def _month(day: date | None) -> str:
    return day.strftime("%Y-%m") if day else "present"
