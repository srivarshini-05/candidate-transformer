"""Recruiter CSV extractor.

Reads a recruiter-provided CSV and produces one
:class:`~src.models.candidate.SourceCandidate` per row. Values come directly
from named columns, so provenance uses
:attr:`~src.models.enums.ExtractionMethod.DIRECT_FIELD` and initial confidence
is full (the source asserts these values verbatim).

Processing is row-isolated: a malformed row is skipped rather than aborting the
whole file. Missing or blank cells simply yield no value for that field.
"""

from __future__ import annotations

import pandas as pd

from ..models.candidate import SourceCandidate, Tracked
from ..models.confidence import Confidence
from ..models.enums import ExtractionMethod, SourceType
from ..models.provenance import Provenance
from ..normalizers import email as email_normalizer
from ..normalizers import phone as phone_normalizer
from ..normalizers import skills as skills_normalizer
from .base import BaseExtractor

# Candidate column names for each canonical field, tried in order. Matching is
# case-insensitive and ignores surrounding whitespace, so common header
# variations are tolerated without configuration.
_COLUMN_ALIASES: dict[str, tuple[str, ...]] = {
    "full_name": ("full_name", "name", "candidate_name", "full name"),
    "email": ("email", "email_address", "e-mail", "email address"),
    "phone": ("phone", "phone_number", "mobile", "contact", "phone number"),
    "location": ("location", "city", "address", "region"),
    "headline": ("headline", "title", "summary", "current_title"),
    "skills": ("skills", "skill", "skillset", "skill_set"),
}

# Delimiter used to split a multi-value skills cell.
_SKILLS_DELIMITER = ","


def _full_confidence() -> Confidence:
    """Confidence for a value read directly from a structured column."""
    return Confidence(score=1.0, extraction_score=1.0)


def _clean_cell(raw: object) -> str | None:
    """Return a stripped string for a cell, or ``None`` if it is empty/NaN."""
    if raw is None:
        return None
    if isinstance(raw, float) and pd.isna(raw):
        return None
    text = str(raw).strip()
    return text or None


class CSVExtractor(BaseExtractor[list[SourceCandidate]]):
    """Extracts candidates from a recruiter CSV, one per row."""

    def __init__(self, source_id: str = "recruiter_csv") -> None:
        """Initialize the extractor.

        Args:
            source_id: Identifier recorded in provenance for every value this
                extractor produces. Defaults to ``"recruiter_csv"``.
        """
        self._source_id = source_id

    def extract(self, csv_path: str) -> list[SourceCandidate]:
        """Extract candidates from a CSV file.

        Args:
            csv_path: Path to the recruiter CSV.

        Returns:
            One :class:`SourceCandidate` per successfully processed row.
            Malformed rows are skipped. Returns an empty list if the file
            cannot be read at all.
        """
        try:
            frame = pd.read_csv(csv_path, dtype=str, keep_default_na=True)
        except (OSError, ValueError, pd.errors.ParserError):
            return []

        resolved = self._resolve_columns(list(frame.columns))

        candidates: list[SourceCandidate] = []
        for row in frame.to_dict(orient="records"):
            try:
                candidate = self._row_to_candidate(row, resolved)
            except Exception:
                # Intentionally broad: a single row may fail for many
                # unforeseeable reasons (unexpected cell types, model
                # validation). Row-level isolation requires that any such
                # failure skips only that row and never aborts the batch.
                continue
            candidates.append(candidate)
        return candidates

    def _resolve_columns(self, columns: list[str]) -> dict[str, str]:
        """Map canonical field names to the actual column names present.

        Args:
            columns: The CSV's column headers.

        Returns:
            A mapping from canonical field name to the matching column header,
            including only fields whose column was found.
        """
        lookup = {col.strip().lower(): col for col in columns}
        resolved: dict[str, str] = {}
        for field, aliases in _COLUMN_ALIASES.items():
            for alias in aliases:
                if alias in lookup:
                    resolved[field] = lookup[alias]
                    break
        return resolved

    def _provenance(
        self, column: str, raw_value: str, method: ExtractionMethod
    ) -> Provenance:
        """Build provenance for a value taken from a named column."""
        return Provenance(
            source_id=self._source_id,
            source_type=SourceType.RECRUITER_CSV,
            extraction_method=method,
            locator=column,
            raw_value=raw_value,
        )

    def _tracked_str(
        self, value: str, column: str, raw_value: str
    ) -> Tracked[str]:
        """Wrap a normalized string with full confidence and provenance."""
        return Tracked[str](
            value=value,
            confidence=_full_confidence(),
            provenance=self._provenance(
                column, raw_value, ExtractionMethod.DIRECT_FIELD
            ),
        )

    def _row_to_candidate(
        self, row: dict[str, object], resolved: dict[str, str]
    ) -> SourceCandidate:
        """Convert a single CSV row into a :class:`SourceCandidate`."""
        full_name = None
        if "full_name" in resolved:
            raw = _clean_cell(row.get(resolved["full_name"]))
            if raw is not None:
                full_name = self._tracked_str(raw, resolved["full_name"], raw)

        emails: list[Tracked[str]] = []
        if "email" in resolved:
            raw = _clean_cell(row.get(resolved["email"]))
            if raw is not None:
                normalized = email_normalizer.normalize(raw)
                if normalized is not None:
                    emails.append(
                        self._tracked_str(normalized, resolved["email"], raw)
                    )

        phones: list[Tracked[str]] = []
        if "phone" in resolved:
            raw = _clean_cell(row.get(resolved["phone"]))
            if raw is not None:
                normalized = phone_normalizer.normalize(raw)
                if normalized is not None:
                    phones.append(
                        self._tracked_str(normalized, resolved["phone"], raw)
                    )

        location = None
        if "location" in resolved:
            raw = _clean_cell(row.get(resolved["location"]))
            if raw is not None:
                location = self._tracked_str(raw, resolved["location"], raw)

        headline = None
        if "headline" in resolved:
            raw = _clean_cell(row.get(resolved["headline"]))
            if raw is not None:
                headline = self._tracked_str(raw, resolved["headline"], raw)

        skills: list[Tracked[str]] = []
        if "skills" in resolved:
            raw = _clean_cell(row.get(resolved["skills"]))
            if raw is not None:
                parts = raw.split(_SKILLS_DELIMITER)
                for normalized in skills_normalizer.normalize_list(parts):
                    skills.append(
                        self._tracked_str(
                            normalized, resolved["skills"], raw
                        )
                    )

        return SourceCandidate(
            full_name=full_name,
            emails=emails,
            phones=phones,
            location=location,
            headline=headline,
            skills=skills,
        )