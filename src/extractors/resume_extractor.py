"""Resume (PDF) extractor.

Extracts candidate data from a resume PDF using ``pdfplumber`` for text and
simple, deterministic rules for each field: regular expressions for email and
phone, a positional heuristic for the full name, and keyword matching against a
small built-in vocabulary for skills.

Because these values are inferred rather than read from labelled fields,
provenance records :attr:`~src.models.enums.ExtractionMethod.REGEX` or
:attr:`~src.models.enums.ExtractionMethod.HEURISTIC` accordingly, and
confidence is below full to reflect extraction uncertainty.
"""

from __future__ import annotations

import re

import pdfplumber

from ..models.candidate import SourceCandidate, Tracked
from ..models.confidence import Confidence
from ..models.enums import ExtractionMethod, SourceType
from ..models.provenance import Provenance
from ..normalizers import email as email_normalizer
from ..normalizers import phone as phone_normalizer
from ..normalizers import skills as skills_normalizer
from ..utils.constants import SKILL_VOCABULARY
from .base import BaseExtractor

# Email candidates: matched then validated/normalized by the email normalizer.
_EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s.]{2,}")

# Phone candidates: a permissive run of digits, spaces, dashes, parens and an
# optional leading "+". Validation is delegated to the phone normalizer.
_PHONE_RE = re.compile(r"\+?[\d][\d\s().-]{7,}\d")

# Confidence levels for inferred values. Regex matches for well-structured
# tokens (email, phone) are more reliable than positional name heuristics.
_REGEX_SCORE = 0.9
_KEYWORD_SCORE = 0.8
_HEURISTIC_SCORE = 0.6


def _compile_skill_patterns() -> list[tuple[str, re.Pattern[str]]]:
    """Pre-compile a whole-token, case-insensitive pattern per skill."""
    patterns: list[tuple[str, re.Pattern[str]]] = []
    for skill in SKILL_VOCABULARY:
        pattern = re.compile(
            r"(?<!\w)" + re.escape(skill) + r"(?!\w)", re.IGNORECASE
        )
        patterns.append((skill, pattern))
    return patterns


_SKILL_PATTERNS = _compile_skill_patterns()


class ResumeExtractor(BaseExtractor[SourceCandidate]):
    """Extracts a single candidate from a resume PDF."""

    def __init__(self, source_id: str = "resume") -> None:
        """Initialize the extractor.

        Args:
            source_id: Identifier recorded in provenance for every value this
                extractor produces. Defaults to ``"resume"``.
        """
        self._source_id = source_id

    def extract(self, pdf_path: str) -> SourceCandidate:
        """Extract a candidate from a resume PDF.

        Args:
            pdf_path: Path to the resume PDF.

        Returns:
            A single :class:`SourceCandidate`. If the PDF cannot be read or
            contains no extractable text, an empty candidate is returned rather
            than raising.
        """
        text = self._read_text(pdf_path)
        lines = [line.strip() for line in text.splitlines() if line.strip()]

        email_tracked = self._extract_email(text)
        phone_tracked = self._extract_phone(text)
        name_tracked = self._extract_name(lines, email_tracked)
        skills = self._extract_skills(text)

        return SourceCandidate(
            full_name=name_tracked,
            emails=[email_tracked] if email_tracked else [],
            phones=[phone_tracked] if phone_tracked else [],
            skills=skills,
        )

    def _read_text(self, pdf_path: str) -> str:
        """Return all extractable text from the PDF, or ``""`` on failure."""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                pages = [page.extract_text() or "" for page in pdf.pages]
        except Exception:
            # Intentionally broad: pdfplumber and its underlying PDF parser
            # raise a wide, largely undocumented range of errors on malformed,
            # encrypted, or non-PDF files. The extractor must degrade to an
            # empty candidate rather than propagate any of them.
            return ""
        return "\n".join(pages)

    def _provenance(
        self, raw_value: str, method: ExtractionMethod, locator: str
    ) -> Provenance:
        """Build provenance for an inferred resume value."""
        return Provenance(
            source_id=self._source_id,
            source_type=SourceType.RESUME,
            extraction_method=method,
            locator=locator,
            raw_value=raw_value,
        )

    def _extract_email(self, text: str) -> Tracked[str] | None:
        """Find and normalize the first valid email in the text."""
        for match in _EMAIL_RE.finditer(text):
            raw = match.group(0)
            normalized = email_normalizer.normalize(raw)
            if normalized is not None:
                return Tracked[str](
                    value=normalized,
                    confidence=Confidence(
                        score=_REGEX_SCORE,
                        extraction_score=_REGEX_SCORE,
                        rationale="regex match in resume text",
                    ),
                    provenance=self._provenance(
                        raw, ExtractionMethod.REGEX, "resume_text"
                    ),
                )
        return None

    def _extract_phone(self, text: str) -> Tracked[str] | None:
        """Find and normalize the first valid phone number in the text."""
        for match in _PHONE_RE.finditer(text):
            raw = match.group(0).strip()
            normalized = phone_normalizer.normalize(raw)
            if normalized is not None:
                return Tracked[str](
                    value=normalized,
                    confidence=Confidence(
                        score=_REGEX_SCORE,
                        extraction_score=_REGEX_SCORE,
                        rationale="regex match in resume text",
                    ),
                    provenance=self._provenance(
                        raw, ExtractionMethod.REGEX, "resume_text"
                    ),
                )
        return None

    def _extract_name(
        self, lines: list[str], email_tracked: Tracked[str] | None
    ) -> Tracked[str] | None:
        """Heuristically pick the full name.

        Uses the first non-empty line that appears before the line containing
        the email; falls back to the first non-empty line. Lines that look like
        contact details rather than a name are skipped.
        """
        email_value = email_tracked.value if email_tracked else None

        for line in lines:
            if email_value and email_value in line.lower():
                break
            if self._looks_like_contact(line):
                continue
            return Tracked[str](
                value=line,
                confidence=Confidence(
                    score=_HEURISTIC_SCORE,
                    extraction_score=_HEURISTIC_SCORE,
                    rationale="first non-contact line before email",
                ),
                provenance=self._provenance(
                    line, ExtractionMethod.HEURISTIC, "resume_first_line"
                ),
            )
        return None

    @staticmethod
    def _looks_like_contact(line: str) -> bool:
        """True if a line resembles contact info rather than a name."""
        if "@" in line:
            return True
        digit_count = sum(ch.isdigit() for ch in line)
        return digit_count >= 5

    def _extract_skills(self, text: str) -> list[Tracked[str]]:
        """Match the built-in skill vocabulary against the resume text."""
        skills: list[Tracked[str]] = []
        seen: set[str] = set()
        for skill, pattern in _SKILL_PATTERNS:
            if pattern.search(text) is None:
                continue
            normalized = skills_normalizer.normalize(skill)
            if not normalized or normalized in seen:
                continue
            seen.add(normalized)
            skills.append(
                Tracked[str](
                    value=normalized,
                    confidence=Confidence(
                        score=_KEYWORD_SCORE,
                        extraction_score=_KEYWORD_SCORE,
                        rationale="keyword match against built-in vocabulary",
                    ),
                    provenance=self._provenance(
                        skill, ExtractionMethod.HEURISTIC, "resume_text"
                    ),
                )
            )
        return skills