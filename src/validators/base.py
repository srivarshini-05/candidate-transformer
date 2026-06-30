"""Validator base class.

Validators perform business-rule checks on candidates that are already
structurally valid (Pydantic has enforced types and field constraints at
construction). They run after extraction or merging, never modify the
candidate, and report problems by returning a list of human-readable error
strings rather than raising.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Union

from ..models.candidate import Candidate, SourceCandidate


class BaseValidator(ABC):
    """Abstract base class for business-rule validators."""

    @abstractmethod
    def validate(
        self, candidate: Union[Candidate, SourceCandidate]
    ) -> list[str]:
        """Validate a candidate against business rules.

        Args:
            candidate: The candidate to check. Must already be a valid model
                instance; structural validation is Pydantic's responsibility.

        Returns:
            An empty list if the candidate satisfies all rules, otherwise a
            list of error messages. Implementations never raise and never
            modify the candidate.
        """
        ...