"""Candidate business-rule validator.

Checks an already-structurally-valid :class:`Candidate` or
:class:`SourceCandidate` against business rules that Pydantic does not (and
should not) enforce: cross-field constraints, duplicates within collections,
and semantic emptiness. It is a pure, deterministic function that returns a
list of error strings and never raises or mutates its input.
"""

from __future__ import annotations

from typing import Union

from ..models.candidate import Candidate, SourceCandidate, Tracked

# Confidence scores are already bounded to [0, 1] by Pydantic; this redundant
# bound is checked as defense-in-depth, per the assignment's "extra safety".
_MIN_SCORE = 0.0
_MAX_SCORE = 1.0


class CandidateValidator:
    """Validates candidates against business rules."""

    def validate(
        self, candidate: Union[Candidate, SourceCandidate]
    ) -> list[str]:
        """Validate a candidate and return any business-rule errors.

        Args:
            candidate: The candidate to check.

        Returns:
            An empty list when valid, otherwise one message per violation. The
            order of messages is deterministic (rules are applied in a fixed
            order). The candidate is never modified.
        """
        errors: list[str] = []

        errors.extend(self._check_has_identity(candidate))
        errors.extend(
            self._check_no_duplicates(candidate.emails, "email")
        )
        errors.extend(
            self._check_no_duplicates(candidate.phones, "phone")
        )
        errors.extend(
            self._check_no_duplicates(candidate.skills, "skill")
        )
        errors.extend(self._check_no_empty_values(candidate))
        errors.extend(self._check_confidence_scores(candidate))

        return errors

    # ----- individual rules --------------------------------------------- #

    @staticmethod
    def _check_has_identity(
        candidate: Union[Candidate, SourceCandidate],
    ) -> list[str]:
        """A candidate must carry at least one identifying value.

        Identity is established by a full name, at least one email, or at least
        one phone. A candidate with none of these cannot be meaningfully acted
        on downstream.
        """
        has_identity = (
            candidate.full_name is not None
            or bool(candidate.emails)
            or bool(candidate.phones)
        )
        if not has_identity:
            return ["candidate has no identifying information"]
        return []

    @staticmethod
    def _check_no_duplicates(
        items: list[Tracked[str]], label: str
    ) -> list[str]:
        """Report duplicate normalized values within a collection.

        Values are already normalized upstream, so equality on
        :attr:`Tracked.value` is the correct comparison. Each duplicated value
        is reported once, in first-seen order.
        """
        seen: set[str] = set()
        duplicates: list[str] = []
        for item in items:
            if item.value in seen and item.value not in duplicates:
                duplicates.append(item.value)
            seen.add(item.value)
        return [
            f"duplicate {label}: {value}" for value in duplicates
        ]

    def _check_no_empty_values(
        self, candidate: Union[Candidate, SourceCandidate]
    ) -> list[str]:
        """Report any tracked value whose string is empty or whitespace-only.

        Pydantic permits empty strings; as a business rule a tracked value
        should always carry meaningful content.
        """
        errors: list[str] = []
        for label, tracked in self._scalar_fields(candidate):
            if tracked is not None and not tracked.value.strip():
                errors.append(f"empty value for field: {label}")
        for label, items in self._collection_fields(candidate):
            for index, item in enumerate(items):
                if not item.value.strip():
                    errors.append(
                        f"empty value in {label} at index {index}"
                    )
        return errors

    def _check_confidence_scores(
        self, candidate: Union[Candidate, SourceCandidate]
    ) -> list[str]:
        """Report confidence scores outside [0, 1] (defense-in-depth)."""
        errors: list[str] = []
        for label, tracked in self._scalar_fields(candidate):
            if tracked is not None and not self._score_in_range(tracked):
                errors.append(
                    f"confidence out of range for field: {label}"
                )
        for label, items in self._collection_fields(candidate):
            for index, item in enumerate(items):
                if not self._score_in_range(item):
                    errors.append(
                        f"confidence out of range in {label} at index {index}"
                    )
        return errors

    # ----- helpers ------------------------------------------------------- #

    @staticmethod
    def _score_in_range(tracked: Tracked[str]) -> bool:
        """True if the tracked value's confidence score is within [0, 1]."""
        return _MIN_SCORE <= tracked.confidence.score <= _MAX_SCORE

    @staticmethod
    def _scalar_fields(
        candidate: Union[Candidate, SourceCandidate],
    ) -> list[tuple[str, Tracked[str] | None]]:
        """The single-valued tracked fields, paired with their names."""
        return [
            ("full_name", candidate.full_name),
            ("location", candidate.location),
            ("headline", candidate.headline),
        ]

    @staticmethod
    def _collection_fields(
        candidate: Union[Candidate, SourceCandidate],
    ) -> list[tuple[str, list[Tracked[str]]]]:
        """The collection tracked fields, paired with their names."""
        return [
            ("emails", candidate.emails),
            ("phones", candidate.phones),
            ("links", candidate.links),
            ("skills", candidate.skills),
        ]