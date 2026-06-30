"""Extractor base class.

Defines the minimal contract every source extractor implements: a single
``extract`` method that turns a source artifact into one or more
:class:`~src.models.candidate.SourceCandidate` records. Extractors never merge
and never assign a ``candidate_id``; identity resolution happens later in the
pipeline.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar("T")


class BaseExtractor(ABC, Generic[T]):
    """Abstract base class for all source extractors.

    Concrete subclasses read a specific source format (a recruiter CSV, a
    resume PDF, etc.) and produce :class:`SourceCandidate` records. The return
    type ``T`` is supplied by each subclass because a single source may
    describe one candidate (a resume) or many (a CSV with one row per
    candidate).
    """

    @abstractmethod
    def extract(self, source: str) -> T:
        """Extract candidate data from a source artifact.

        Args:
            source: Path to the source artifact (e.g. a CSV or PDF file).

        Returns:
            The extracted data, whose concrete type ``T`` is defined by the
            subclass (e.g. a single :class:`SourceCandidate` or a list of
            them).
        """
        ...