"""Merge engine base class.

Defines the minimal contract for a merger: turn a list of per-source
:class:`~src.models.candidate.SourceCandidate` records into a list of resolved,
canonical :class:`~src.models.candidate.Candidate` records. The merger performs
entity resolution, conflict resolution, provenance preservation, and
``candidate_id`` assignment. It does not extract, normalize, or project.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..models.candidate import Candidate, SourceCandidate


class BaseMerger(ABC):
    """Abstract base class for merge engines."""

    @abstractmethod
    def merge(self, candidates: list[SourceCandidate]) -> list[Candidate]:
        """Resolve and merge per-source candidates into canonical candidates.

        Args:
            candidates: Per-source candidate records produced by extractors.

        Returns:
            One :class:`Candidate` per resolved entity.
        """
        ...