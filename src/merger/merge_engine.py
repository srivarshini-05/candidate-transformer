"""Merge engine.

Converts a list of per-source :class:`SourceCandidate` records into a list of
resolved canonical :class:`Candidate` records.

Pipeline within :meth:`MergeEngine.merge`:

1. Drop completely empty source candidates.
2. Group remaining candidates into entities via connected components, where an
   edge exists when two candidates share a normalized email or phone, or
   (only when both lack any email and phone) share a normalized full name.
3. Merge each group: scalar fields by a deterministic conflict-resolution
   policy, collection fields by deduplicated, deterministically ordered union.
4. Sort groups by a deterministic key and assign sequential ``candidate_id``s.

Every ordering decision derives from values intrinsic to the data (the
normalized values, confidence, source type), never from input position, so the
same input always yields byte-identical output.

This module performs no extraction, normalization, or projection.
"""

from __future__ import annotations

from ..models.candidate import (
    Candidate,
    Education,
    SourceCandidate,
    Tracked,
    WorkExperience,
)
from ..models.enums import SourceType
from .base import BaseMerger

# Source types considered "structured" and preferred during conflict
# resolution ties. Lower rank wins.
_SOURCE_PRIORITY: dict[SourceType, int] = {
    SourceType.RECRUITER_CSV: 0,
    SourceType.ATS_JSON: 0,
    SourceType.RESUME: 1,
    SourceType.LINKEDIN: 1,
    SourceType.GITHUB: 1,
    SourceType.RECRUITER_NOTES: 1,
    SourceType.UNKNOWN: 2,
}
_DEFAULT_SOURCE_RANK = 2


def _tracked_sort_key(item: Tracked[str]) -> tuple[float, int, str]:
    """Conflict-resolution key for a tracked value (smaller wins).

    Orders by, in priority: highest confidence, then structured source
    preferred over unstructured, then lexicographically smallest value. The
    first two components are negated/ranked so that ``min`` selects the winner,
    and the final component guarantees a total order with no ties.
    """
    rank = _SOURCE_PRIORITY.get(item.provenance.source_type, _DEFAULT_SOURCE_RANK)
    return (-item.confidence.score, rank, item.value)


class MergeEngine(BaseMerger):
    """Deterministic entity-resolution and conflict-resolution engine."""

    def merge(self, candidates: list[SourceCandidate]) -> list[Candidate]:
        """Resolve and merge per-source candidates into canonical candidates.

        Args:
            candidates: Per-source candidate records.

        Returns:
            One :class:`Candidate` per resolved entity, ordered by the
            deterministic sort key and assigned sequential ids.
        """
        non_empty = [c for c in candidates if not self._is_empty(c)]
        groups = self._group_candidates(non_empty)

        merged = [self._merge_group(group) for group in groups]
        merged.sort(key=self._candidate_sort_key)

        result: list[Candidate] = []
        for index, source_group_merged in enumerate(merged, start=1):
            candidate_id = f"candidate_{index:04d}"
            result.append(
                source_group_merged.model_copy(
                    update={"candidate_id": candidate_id}
                )
            )
        return result

    # ----- Step 1: emptiness -------------------------------------------- #

    @staticmethod
    def _is_empty(candidate: SourceCandidate) -> bool:
        """True if the candidate carries no meaningful identifying data.

        A candidate is empty when it has no full name, no emails, no phones,
        and no skills.
        """
        return (
            candidate.full_name is None
            and not candidate.emails
            and not candidate.phones
            and not candidate.skills
        )

    # ----- Step 2: grouping --------------------------------------------- #

    def _group_candidates(
        self, candidates: list[SourceCandidate]
    ) -> list[list[SourceCandidate]]:
        """Group candidates into entities via connected components.

        An edge exists between two candidates when they share a normalized
        email or phone, or — only when both have no email and no phone — share
        the same normalized full name. Connected components make grouping
        transitive and independent of candidate order.
        """
        n = len(candidates)
        parent = list(range(n))

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a: int, b: int) -> None:
            ra, rb = find(a), find(b)
            if ra != rb:
                # Attach the larger root index under the smaller for stability.
                parent[max(ra, rb)] = min(ra, rb)

        # Index candidates by each contact key. Sharing a key means an edge.
        email_index: dict[str, list[int]] = {}
        phone_index: dict[str, list[int]] = {}
        # Name index only for candidates that have neither email nor phone.
        name_index: dict[str, list[int]] = {}

        for i, cand in enumerate(candidates):
            emails = self._values(cand.emails)
            phones = self._values(cand.phones)
            for email in emails:
                email_index.setdefault(email, []).append(i)
            for phone in phones:
                phone_index.setdefault(phone, []).append(i)
            if not emails and not phones and cand.full_name is not None:
                name_index.setdefault(cand.full_name.value, []).append(i)

        for index in (email_index, phone_index, name_index):
            for members in index.values():
                first = members[0]
                for other in members[1:]:
                    union(first, other)

        # Collect components, preserving each candidate's original index so
        # within-group operations remain deterministic.
        components: dict[int, list[SourceCandidate]] = {}
        for i, cand in enumerate(candidates):
            components.setdefault(find(i), []).append(cand)
        return list(components.values())

    @staticmethod
    def _values(items: list[Tracked[str]]) -> list[str]:
        """Extract the normalized string values from tracked items."""
        return [item.value for item in items]

    # ----- Step 3: merging ---------------------------------------------- #

    def _merge_group(self, group: list[SourceCandidate]) -> Candidate:
        """Merge one group of candidates into a single canonical candidate.

        ``candidate_id`` is set to a placeholder here and replaced with the
        final sequential id after groups are sorted.
        """
        full_name = self._choose_best(
            [c.full_name for c in group if c.full_name is not None]
        )
        location = self._choose_best(
            [c.location for c in group if c.location is not None]
        )
        headline = self._choose_best(
            [c.headline for c in group if c.headline is not None]
        )

        emails = self._merge_collection([t for c in group for t in c.emails])
        phones = self._merge_collection([t for c in group for t in c.phones])
        skills = self._merge_collection([t for c in group for t in c.skills])
        links = self._merge_collection([t for c in group for t in c.links])

        # Future enhancement: Implement dedicated merge logic for work
        # experience and education. Correctly merging work history requires
        # matching records by company, title, and dates, which is beyond the
        # current scope, so these fields are intentionally left empty.
        work_experience: list[WorkExperience] = []
        education: list[Education] = []

        return Candidate(
            candidate_id="candidate_0000",
            full_name=full_name,
            emails=emails,
            phones=phones,
            location=location,
            links=links,
            headline=headline,
            skills=skills,
            work_experience=work_experience,
            education=education,
        )

    @staticmethod
    def _choose_best(items: list[Tracked[str]]) -> Tracked[str] | None:
        """Select the winning tracked value via the conflict-resolution policy.

        Returns the value with highest confidence, breaking ties by preferring
        structured sources and then by the lexicographically smallest value.
        The winner retains its own provenance and confidence. Returns ``None``
        for an empty input.
        """
        if not items:
            return None
        return min(items, key=_tracked_sort_key)

    def _merge_collection(
        self, items: list[Tracked[str]]
    ) -> list[Tracked[str]]:
        """Union a collection field, deduplicating on the normalized value.

        Among items sharing a normalized value, the survivor is chosen by the
        same conflict-resolution policy used for scalars, so it keeps the most
        trustworthy provenance. The result is sorted by normalized value for
        deterministic ordering.
        """
        best_by_value: dict[str, Tracked[str]] = {}
        for item in items:
            current = best_by_value.get(item.value)
            if current is None or _tracked_sort_key(item) < _tracked_sort_key(
                current
            ):
                best_by_value[item.value] = item
        return [best_by_value[value] for value in sorted(best_by_value)]

    # ----- Step 4: id assignment ---------------------------------------- #

    @staticmethod
    def _candidate_sort_key(candidate: Candidate) -> tuple[str, str, str]:
        """Deterministic ordering key for assigning sequential ids.

        Orders by primary (smallest) email, then primary phone, then full name.
        Collections are already sorted, so element 0 is the deterministic
        primary. Missing components sort before present ones via empty strings.
        """
        primary_email = candidate.emails[0].value if candidate.emails else ""
        primary_phone = candidate.phones[0].value if candidate.phones else ""
        full_name = candidate.full_name.value if candidate.full_name else ""
        return (primary_email, primary_phone, full_name)