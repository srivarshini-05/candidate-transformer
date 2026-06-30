"""Shared constants for the pipeline.

Houses vocabulary and other fixed values that more than one layer may need, so
they are defined once rather than duplicated across extractors, the merge
engine, or validators.
"""

from __future__ import annotations

# Built-in skill vocabulary. Each entry is matched case-insensitively as a whole
# token/phrase by consumers; the canonical form is produced by the skills
# normalizer. Defined here so extractors and any later layer share one source
# of truth.
SKILL_VOCABULARY: tuple[str, ...] = (
    "Python",
    "Java",
    "C++",
    "SQL",
    "Machine Learning",
    "Data Science",
    "Git",
    "Docker",
    "AWS",
)