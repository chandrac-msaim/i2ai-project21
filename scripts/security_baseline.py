"""Frozen pre-milestone prompts/guards, from repository commit 9c2f88a.

Copied from this project's own elective_agent.py for a reproducible comparison;
not third-party code. Keep fixed when changing production defenses.
"""
import re

from app.agents.base import DEFAULT_SYSTEM, ungrounded_numbers

BASE_SYSTEM = DEFAULT_SYSTEM


def extraction_prompt(resume: str, undergrad: str = "") -> str:
    return (f"Resume:\n{resume[:1500] or '(none)'}\n\nUndergraduate degree:\n{undergrad[:500] or '(none)'}\n\n"
            "List up to 5 short academic interests (2-4 words each) for choosing graduate "
            "electives, one per line, no numbering, nothing else.")


def reason_prompt(label: str) -> str:
    return (f"The student's interests: {label}.\nFor each course write one line, at most 20 words, "
            "on why it suits the student. Use only these facts. Format exactly: <course code>: <reason>\n"
            f"95-841 Responsible AI Governance | matched interest: {label}")


def usable_reason(reason: str, prompt: str) -> bool:
    if re.search(r"matched interest|popularity \d|\|", reason, re.IGNORECASE) or len(reason.split()) < 3:
        return False
    return not ungrounded_numbers(reason, prompt)
