"""Stand-ins for external services."""

from app.schemas.assessment import FitAssessment


class FakeLLM:
    """Gives prepared replies in order, raising any that are exceptions."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.prompts = []

    def complete(self, system, user, reply_type):
        self.prompts.append((system, user))
        reply = self.replies.pop(0)
        if isinstance(reply, BaseException):
            raise reply
        return reply


def make_assessment(score=80, evidence=("Python",), gaps=()) -> FitAssessment:
    """Return an assessment with one match for each piece of evidence."""
    matches = [{"requirement": quote, "evidence": quote} for quote in evidence]
    return FitAssessment(score=score, summary="Good fit.", matches=matches, gaps=list(gaps))
