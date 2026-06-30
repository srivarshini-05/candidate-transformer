"""Candidate pipeline orchestration.

Coordinates the full workflow end to end: read inputs, extract per-source
candidates, validate and discard invalid ones, merge into canonical
candidates, validate again, and project each survivor through the configured
projection. The pipeline contains no business logic of its own — every rule
lives in the modules it calls. It only sequences those modules and threads
source labels through so that collected errors are traceable.

The orchestration is deterministic and free of global state, logging, and
printing. A missing or unreadable input file does not halt the run; the
remaining inputs are still processed.
"""

from __future__ import annotations

import os
from typing import Any

from .extractors.csv_extractor import CSVExtractor
from .extractors.resume_extractor import ResumeExtractor
from .merger.merge_engine import MergeEngine
from .models.candidate import Candidate, SourceCandidate
from .projector.projection_engine import ProjectionEngine
from .validators.candidate_validator import CandidateValidator

# A source candidate paired with a human-readable label identifying the file it
# came from, used only to give collected errors traceable context.
_LabeledSource = tuple[str, SourceCandidate]


class CandidatePipeline:
    """Orchestrates extraction, validation, merging, and projection."""

    def __init__(self) -> None:
        """Construct the pipeline with default component instances."""
        self._csv_extractor = CSVExtractor()
        self._resume_extractor = ResumeExtractor()
        self._merger = MergeEngine()
        self._validator = CandidateValidator()
        self._projector = ProjectionEngine()

    def run(
        self,
        csv_path: str | None,
        resume_paths: list[str],
        projection_config: dict[str, Any],
    ) -> dict[str, Any]:
        """Run the full pipeline and return projected candidates and errors.

        Args:
            csv_path: Path to a recruiter CSV, or ``None`` to skip CSV input.
            resume_paths: Paths to zero or more resume PDFs.
            projection_config: Configuration passed to the projection engine.

        Returns:
            A dictionary with two keys: ``"candidates"`` (the list of projected
            candidate dictionaries) and ``"errors"`` (a list of traceable
            validation error strings). Both are deterministic for a given
            input.
        """
        errors: list[str] = []

        labeled_sources = self._extract(csv_path, resume_paths)
        valid_sources = self._validate_sources(labeled_sources, errors)

        merged = self._merge(valid_sources)
        valid_merged = self._validate_merged(merged, errors)

        candidates = self._project(valid_merged, projection_config)

        return {"candidates": candidates, "errors": errors}

    # ----- Step 1 & 2: input + extraction -------------------------------- #

    def _extract(
        self, csv_path: str | None, resume_paths: list[str]
    ) -> list[_LabeledSource]:
        """Read inputs and run extractors, labelling each result by source.

        A missing or unreadable file yields no (or an empty) candidate and
        never halts the run; extractors already degrade gracefully on such
        input.
        """
        labeled: list[_LabeledSource] = []

        if csv_path is not None:
            label = os.path.basename(csv_path) or csv_path
            for candidate in self._csv_extractor.extract(csv_path):
                labeled.append((label, candidate))

        for path in resume_paths:
            label = os.path.basename(path) or path
            candidate = self._resume_extractor.extract(path)
            labeled.append((label, candidate))

        return labeled

    # ----- Step 3: validate source candidates ---------------------------- #

    def _validate_sources(
        self, labeled_sources: list[_LabeledSource], errors: list[str]
    ) -> list[SourceCandidate]:
        """Validate each source candidate, discarding the invalid ones.

        Errors are appended (prefixed with the source label) to the shared
        error list. One invalid candidate never stops processing of the rest.
        """
        valid: list[SourceCandidate] = []
        for label, candidate in labeled_sources:
            issues = self._validator.validate(candidate)
            if issues:
                errors.extend(f"{label}: {issue}" for issue in issues)
                continue
            valid.append(candidate)
        return valid

    # ----- Step 4: merge ------------------------------------------------- #

    def _merge(self, sources: list[SourceCandidate]) -> list[Candidate]:
        """Merge valid source candidates into canonical candidates."""
        return self._merger.merge(sources)

    # ----- Step 5: validate merged candidates ---------------------------- #

    def _validate_merged(
        self, merged: list[Candidate], errors: list[str]
    ) -> list[Candidate]:
        """Validate each merged candidate, discarding the invalid ones.

        Errors are prefixed with the candidate's id for traceability.
        """
        valid: list[Candidate] = []
        for candidate in merged:
            issues = self._validator.validate(candidate)
            if issues:
                errors.extend(
                    f"merged {candidate.candidate_id}: {issue}"
                    for issue in issues
                )
                continue
            valid.append(candidate)
        return valid

    # ----- Step 6: project ----------------------------------------------- #

    def _project(
        self, candidates: list[Candidate], projection_config: dict[str, Any]
    ) -> list[dict[str, Any]]:
        """Project each valid merged candidate using the projection engine."""
        return [
            self._projector.project(candidate, projection_config)
            for candidate in candidates
        ]