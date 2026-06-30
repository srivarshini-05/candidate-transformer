"""Shared enumerations for the model layer.

These enums form the controlled vocabulary used across the pipeline to describe
where a value came from and how it was obtained. They live here, rather than
inside any single model module, because they are referenced by provenance,
extractors, normalizers, and the merge engine alike.

Both enums subclass ``str`` so their members serialize to plain strings in JSON
output, keeping the canonical representation readable and deterministic.
"""

from __future__ import annotations

from enum import Enum


class SourceType(str, Enum):
    """Coarse classification of the source a value originated from.

    The set is intentionally small and closed. Add a member when a new source
    adapter is introduced; downstream confidence scoring and conflict
    resolution may treat structured and unstructured sources differently.
    """

    RECRUITER_CSV = "recruiter_csv"
    ATS_JSON = "ats_json"
    RESUME = "resume"
    RECRUITER_NOTES = "recruiter_notes"
    GITHUB = "github"
    LINKEDIN = "linkedin"
    UNKNOWN = "unknown"


class ExtractionMethod(str, Enum):
    """How a value was obtained from its source.

    Recorded for explainability: a value read directly from a structured field
    is generally more trustworthy than one inferred by a regular expression or
    a language model, and surfacing the method lets reviewers reason about that
    difference.
    """

    DIRECT_FIELD = "direct_field"
    REGEX = "regex"
    NER = "ner"
    LLM = "llm"
    HEURISTIC = "heuristic"
    MANUAL = "manual"
    UNKNOWN = "unknown"