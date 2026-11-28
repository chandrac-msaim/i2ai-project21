"""Second person -> third person for text the AI wrote to the student.

The schedule explanation is written to the student ("your interest in AI governance"). The advisor reads the same
stored text as "the student's interest in AI governance". The AI's wording is built from a few fixed phrases (see
`schedule_agent.template_explanation` and `elective_agent.elective_sentence`), so a short ordered list of
replacements is enough; the stored text is never changed.
"""
import re

_PHRASES = (  # most specific first
    (r"\bso register early\b", "so the student should register early"),
    (r"\bYour\b", "The student's"),
    (r"\byour\b", "the student's"),
    (r"\bYou\b", "The student"),
    (r"\byou\b", "the student"),
)


def to_third_person(text: str | None) -> str | None:
    if not text:
        return text
    for pattern, replacement in _PHRASES:
        text = re.sub(pattern, replacement, text)
    return re.sub(r"(?m)^(- )the student's", r"\1The student's", text)  # a bullet that starts with it
