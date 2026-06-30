"""Confidence model.

Confidence answers *"how much should we trust this value?"* It is a score in
the closed interval ``[0.0, 1.0]``.

The model is deliberately minimal: an authoritative :attr:`score`, an optional
:attr:`extraction_score` recording how certain extraction was (kept because it
is a real, distinct signal a source can report), and an optional human-readable
:attr:`rationale`. It contains no scoring logic and no derived fields; the
confidence engine computes the numbers, this class only stores and validates
them.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class Confidence(BaseModel):
    """A trust score for a single value.

    :attr:`score` is the authoritative value read downstream. :attr:`rationale`
    and :attr:`extraction_score` are optional and exist for explainability.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Authoritative confidence in [0.0, 1.0], read downstream.",
    )
    rationale: str | None = Field(
        default=None,
        description=(
            "Optional short, human-readable explanation of how the score was "
            "derived, for auditability."
        ),
    )
    extraction_score: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description=(
            "Optional confidence that the value was read correctly from its "
            "source, as reported by extraction."
        ),
    )