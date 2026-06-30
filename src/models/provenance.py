"""Provenance model.

Provenance answers *"where did this value come from?"* for every value in the
pipeline. It is recorded at the field level (carried inside each ``Tracked``
value) rather than per record, so the origin of each individual piece of data
can be explained independently.

The model is a single flat, immutable data container. It holds no logic;
extractors populate it, and downstream stages read it.
"""

from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field

from .enums import ExtractionMethod, SourceType


class Provenance(BaseModel):
    """Field-level record of where a single value came from and how.

    One :class:`Provenance` instance accompanies one value. It identifies the
    source, how the value was extracted, where within the source it was found,
    and the original pre-normalization text so that normalization can be
    audited.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    source_id: str = Field(
        ...,
        min_length=1,
        description=(
            "Stable identifier for the contributing source within a pipeline "
            "run, used to link values back to their origin and to deduplicate."
        ),
    )
    source_type: SourceType = Field(
        default=SourceType.UNKNOWN,
        description="Coarse classification of the source.",
    )
    extraction_method: ExtractionMethod = Field(
        default=ExtractionMethod.UNKNOWN,
        description="How the value was extracted from the source.",
    )
    locator: str | None = Field(
        default=None,
        description=(
            "Precise location of the value within the source, e.g. a CSV "
            "column name, a JSON pointer, a URL, or 'page 2'. Optional and "
            "never parsed for meaning."
        ),
    )
    raw_value: str | None = Field(
        default=None,
        description=(
            "The original, pre-normalization text as it appeared in the "
            "source, retained so normalization can be explained and audited."
        ),
    )
    extracted_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="UTC timestamp at which the value was extracted.",
    )