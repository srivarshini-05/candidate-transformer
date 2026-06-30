"""Projection engine base class.

Defines the minimal contract for a projector: turn a canonical
:class:`~src.models.candidate.Candidate` into a plain ``dict`` ready for JSON
serialization, shaped by a runtime configuration. The projector performs no
extraction, normalization, or merging.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from ..models.candidate import Candidate


class BaseProjector(ABC):
    """Abstract base class for projection engines."""

    @abstractmethod
    def project(self, candidate: Candidate, config: dict[str, Any]) -> dict[str, Any]:
        """Project a candidate into a configured output dictionary.

        Args:
            candidate: The canonical candidate to project.
            config: Runtime configuration controlling field selection,
                renaming, and whether confidence and provenance are included.

        Returns:
            A plain dictionary suitable for JSON serialization.
        """
        ...