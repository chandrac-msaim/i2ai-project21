"""Keyword fallback for the InterestExtractor when the LLM is unavailable.

Labels match the persona interests in scripts/reference_data.py (PERSONAS), plus a few undergraduate-major
labels. Each keyword matches at a word start (case-insensitive), so "api" matches "APIs" but not "capital".
"""
import re

from app.llm.academic_topics import INTEREST_KEYWORDS


_PATTERNS = {label: [re.compile(rf"(?<!\w){re.escape(k)}", re.IGNORECASE) for k in keywords]
             for label, keywords in INTEREST_KEYWORDS.items()}


def keyword_labels(text: str, skip: set[str] = frozenset(), limit: int = 5) -> list[str]:
    """Labels whose keywords appear in `text`, most keyword hits first; labels in `skip` (lower case) left out."""
    hits = {label: sum(len(p.findall(text)) for p in patterns) for label, patterns in _PATTERNS.items()
            if label.lower() not in skip}
    ranked = sorted((label for label, n in hits.items() if n), key=lambda label: -hits[label])
    return ranked[:limit]
