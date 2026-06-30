"""Skill normalization.

Cleans up free-text skill strings: trims, collapses internal whitespace, and
applies consistent title-casing so that all case variants of a skill collapse
to a single canonical form (``python``, ``PYTHON``, ``PyThOn`` -> ``Python``).
A small dictionary of common technical acronyms is preserved in their
conventional casing (``sql`` -> ``SQL``, ``javascript`` -> ``JavaScript``).
This makes skills comparable for deduplication and merging. Pure,
deterministic, dependency-free.
"""

from __future__ import annotations

import re

_WHITESPACE_RE = re.compile(r"\s+")

# Canonical casing for common technical skills whose conventional form is not
# plain title case. Matched case-insensitively against the whole cleaned value.
SPECIAL_SKILLS: dict[str, str] = {
    "sql": "SQL",
    "aws": "AWS",
    "gcp": "GCP",
    "api": "API",
    "rest": "REST",
    "html": "HTML",
    "css": "CSS",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "c++": "C++",
    "c#": "C#",
}


def _normalize_token(token: str) -> str:
    """Title-case a single whitespace-delimited token.

    Applies one consistent rule regardless of the input's original casing:
    the first character is uppercased and the rest lowercased. This guarantees
    that every case variant of a skill maps to the same canonical form
    (``python``, ``PYTHON``, ``PyThOn`` all become ``Python``), so duplicates
    collapse during merging.
    """
    return token[:1].upper() + token[1:].lower()


def normalize(value: str) -> str:
    """Normalize a single skill string.

    Trims surrounding whitespace, collapses repeated internal whitespace to a
    single space, and normalizes casing token by token. Known technical
    acronyms (see :data:`SPECIAL_SKILLS`) are returned in their conventional
    casing instead. Returns an empty string if the input is not a string or
    contains no usable characters.

    Args:
        value: The raw skill string, e.g. ``" PYTHON "`` or ``"machine  learning"``.

    Returns:
        The normalized skill, e.g. ``"Python"``, ``"Machine Learning"``, or
        ``"SQL"``. May be an empty string for empty/whitespace-only input.
    """
    if not isinstance(value, str):
        return ""

    cleaned = _WHITESPACE_RE.sub(" ", value.strip())
    if not cleaned:
        return ""

    # Preserve conventional casing for known technical acronyms, matched
    # case-insensitively against the whole cleaned value.
    special = SPECIAL_SKILLS.get(cleaned.lower())
    if special is not None:
        return special

    return " ".join(_normalize_token(tok) for tok in cleaned.split(" "))


def normalize_list(skills: list[str]) -> list[str]:
    """Normalize a list of skills, deduplicating while preserving order.

    Each entry is normalized via :func:`normalize`. Empty results are dropped,
    and duplicates (after normalization) are removed, keeping the first
    occurrence so input order is preserved.

    Args:
        skills: Raw skill strings.

    Returns:
        Normalized, de-duplicated skills in first-seen order.
    """
    seen: set[str] = set()
    result: list[str] = []
    for raw in skills:
        normalized = normalize(raw)
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        result.append(normalized)
    return result