"""Canonical candidate models.

This module defines the two states a candidate passes through in the pipeline:

* :class:`SourceCandidate` — a candidate as described by **one** source, the
  output of an extractor and the input/output of normalizers. It has no
  ``candidate_id`` because identity is not resolved until merging.
* :class:`Candidate` — the final, canonical, merged profile, produced by the
  merge engine. It carries a ``candidate_id`` identifying the resolved entity.

Both share the same structure and wrap every top-level value in the single
generic :class:`Tracked` container, so a value always travels with its
provenance and confidence. Nested records (:class:`WorkExperience`,
:class:`Education`) use plain fields with one provenance and one confidence for
the whole record, since such a record is contributed by a single source as a
unit.

These models hold no business logic. Extraction, normalization, merging, and
scoring live in other layers and only populate this structure.
"""

from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

from .confidence import Confidence
from .provenance import Provenance

T = TypeVar("T")


class Tracked(BaseModel, Generic[T]):
    """A single value bundled with its provenance and confidence.

    ``Tracked`` is the atom of both candidate models. Wherever the pipeline
    would otherwise store a bare value, it stores a ``Tracked`` so the value
    never travels without knowing where it came from and how much it should be
    trusted. The same wrapper is used in every state of the data; pre-merge,
    the provenance is identical across a record's fields by construction, which
    keeps the field contract uniform and robust.
    """

    model_config = ConfigDict(extra="forbid")

    value: T = Field(..., description="The (normalized) value.")
    confidence: Confidence = Field(
        ..., description="Trust score for this value."
    )
    provenance: Provenance = Field(
        ..., description="Field-level origin of this value."
    )


class WorkExperience(BaseModel):
    """A single position in a candidate's work history.

    A work entry is contributed by one source as a unit, so it carries one
    provenance and one confidence for the whole record rather than wrapping
    each inner field.
    """

    model_config = ConfigDict(extra="forbid")

    company: str | None = Field(default=None, description="Employer name.")
    title: str | None = Field(default=None, description="Role title.")
    start_date: str | None = Field(
        default=None,
        description="Start date as a normalized string (e.g. ISO 'YYYY-MM').",
    )
    end_date: str | None = Field(
        default=None,
        description="End date as a normalized string, or None if current.",
    )
    description: str | None = Field(
        default=None, description="Free-text description of the role."
    )

    provenance: Provenance = Field(
        ..., description="Origin of this work-experience record."
    )
    confidence: Confidence = Field(
        ..., description="Trust score for this work-experience record."
    )


class Education(BaseModel):
    """A single educational record.

    Like :class:`WorkExperience`, it is contributed as a unit and carries one
    provenance and one confidence for the whole record.
    """

    model_config = ConfigDict(extra="forbid")

    institution: str | None = Field(
        default=None, description="School or university name."
    )
    degree: str | None = Field(
        default=None, description="Degree or qualification."
    )
    field_of_study: str | None = Field(
        default=None, description="Major or field of study."
    )
    start_date: str | None = Field(
        default=None, description="Start date as a normalized string."
    )
    end_date: str | None = Field(
        default=None,
        description="End/graduation date as a normalized string.",
    )

    provenance: Provenance = Field(
        ..., description="Origin of this education record."
    )
    confidence: Confidence = Field(
        ..., description="Trust score for this education record."
    )


class SourceCandidate(BaseModel):
    """A candidate as described by a single source.

    Produced by an extractor and passed through normalizers. It has no
    ``candidate_id``: identity across sources is not resolved until merging.
    Every field is optional or defaults to empty so that partial or malformed
    sources still yield a valid record (graceful degradation).
    """

    model_config = ConfigDict(extra="forbid")

    full_name: Tracked[str] | None = Field(
        default=None, description="Candidate's full name."
    )
    emails: list[Tracked[str]] = Field(
        default_factory=list,
        description="Email addresses, each independently tracked.",
    )
    phones: list[Tracked[str]] = Field(
        default_factory=list,
        description="Phone numbers, each independently tracked.",
    )
    location: Tracked[str] | None = Field(
        default=None, description="Normalized location string."
    )
    links: list[Tracked[str]] = Field(
        default_factory=list,
        description="Profile or portfolio URLs (GitHub, LinkedIn, etc.).",
    )
    headline: Tracked[str] | None = Field(
        default=None, description="Short professional headline or summary."
    )
    skills: list[Tracked[str]] = Field(
        default_factory=list,
        description="Skills, each independently tracked.",
    )
    work_experience: list[WorkExperience] = Field(
        default_factory=list, description="Work history."
    )
    education: list[Education] = Field(
        default_factory=list, description="Education history."
    )


class Candidate(BaseModel):
    """The final canonical, merged candidate profile.

    Produced by the merge engine from one or more :class:`SourceCandidate`
    instances that were resolved to the same person. Structurally identical to
    :class:`SourceCandidate`, but with a required ``candidate_id`` identifying
    the resolved entity. All other fields degrade gracefully.
    """

    model_config = ConfigDict(extra="forbid")

    candidate_id: str = Field(
        ...,
        min_length=1,
        description=(
            "Stable identifier for the resolved candidate within a pipeline "
            "run, assigned by the merge stage."
        ),
    )
    full_name: Tracked[str] | None = Field(
        default=None, description="Candidate's full name."
    )
    emails: list[Tracked[str]] = Field(
        default_factory=list,
        description="Email addresses, each independently tracked.",
    )
    phones: list[Tracked[str]] = Field(
        default_factory=list,
        description="Phone numbers, each independently tracked.",
    )
    location: Tracked[str] | None = Field(
        default=None, description="Normalized location string."
    )
    links: list[Tracked[str]] = Field(
        default_factory=list,
        description="Profile or portfolio URLs (GitHub, LinkedIn, etc.).",
    )
    headline: Tracked[str] | None = Field(
        default=None, description="Short professional headline or summary."
    )
    skills: list[Tracked[str]] = Field(
        default_factory=list,
        description="Skills, each independently tracked.",
    )
    work_experience: list[WorkExperience] = Field(
        default_factory=list, description="Work history."
    )
    education: list[Education] = Field(
        default_factory=list, description="Education history."
    )