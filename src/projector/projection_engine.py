"""Projection engine.

Converts a canonical :class:`Candidate` into a plain ``dict`` ready for JSON
output, shaped entirely by a runtime configuration so the output can be
reshaped without code changes.

Supported configuration keys (all optional):

* ``fields``: list of canonical field names to include, in order. When absent
  or empty, all known fields are included. An unrecognized name raises
  ``ValueError`` so configuration mistakes are caught early.
* ``rename``: mapping from canonical field name to the key used in the output.
* ``include_confidence``: when true, each value is emitted as
  ``{"value": ..., "confidence": <score>}`` instead of the bare value.
* ``include_provenance``: when true, a ``provenance`` block is added to each
  emitted value object.
* ``omit_null_fields``: when true, fields whose projected value is ``None`` or
  an empty list are removed from the output entirely.

The engine performs no extraction, normalization, or merging. It is purely a
deterministic transformation of an already-resolved candidate.
"""

from __future__ import annotations

from typing import Any

from ..models.candidate import Candidate, Tracked
from .base import BaseProjector

# Canonical fields and their shape, in canonical output order. The shape tells
# the engine how to project each field's value.
#   "id"         -> a plain string (candidate_id), emitted as-is
#   "scalar"     -> an optional single Tracked value
#   "collection" -> a list of Tracked values
#   "records"    -> a list of nested record models (work_experience, education)
_FIELD_SHAPES: dict[str, str] = {
    "candidate_id": "id",
    "full_name": "scalar",
    "emails": "collection",
    "phones": "collection",
    "location": "scalar",
    "links": "collection",
    "headline": "scalar",
    "skills": "collection",
    "work_experience": "records",
    "education": "records",
}

# Default field order when ``fields`` is not specified.
_DEFAULT_FIELDS: tuple[str, ...] = tuple(_FIELD_SHAPES.keys())


class ProjectionEngine(BaseProjector):
    """Deterministic, configuration-driven candidate projector."""

    def project(self, candidate: Candidate, config: dict[str, Any]) -> dict[str, Any]:
        """Project a candidate into a configured output dictionary.

        Args:
            candidate: The canonical candidate to project.
            config: Runtime configuration (see module docstring for keys).

        Returns:
            A plain, JSON-serializable dictionary.
        """
        fields = config.get("fields") or _DEFAULT_FIELDS
        rename: dict[str, str] = config.get("rename", {})
        include_confidence = bool(config.get("include_confidence", False))
        include_provenance = bool(config.get("include_provenance", False))
        omit_null = bool(config.get("omit_null_fields", False))

        result: dict[str, Any] = {}
        for field in fields:
            if field not in _FIELD_SHAPES:
                # Fail fast on configuration mistakes rather than silently
                # producing output that omits the requested field.
                raise ValueError(f"Unknown projection field: {field}")

            projected = self._project_field(
                candidate, field, include_confidence, include_provenance
            )

            if omit_null and self._is_empty(projected):
                continue

            output_key = rename.get(field, field)
            result[output_key] = projected
        return result

    # ----- field dispatch ----------------------------------------------- #

    def _project_field(
        self,
        candidate: Candidate,
        field: str,
        include_confidence: bool,
        include_provenance: bool,
    ) -> Any:
        """Project a single canonical field according to its shape."""
        shape = _FIELD_SHAPES[field]
        raw = getattr(candidate, field)

        if shape == "id":
            return raw

        if shape == "scalar":
            if raw is None:
                return None
            return self._project_value(
                raw, include_confidence, include_provenance
            )

        if shape == "collection":
            return self._project_collection(
                raw, include_confidence, include_provenance
            )

        # shape == "records"
        return self._project_records(raw, include_provenance)

    # ----- value projection --------------------------------------------- #

    @staticmethod
    def _project_value(
        tracked: Tracked[Any],
        include_confidence: bool,
        include_provenance: bool,
    ) -> Any:
        """Project one tracked value.

        Returns the bare value when neither confidence nor provenance is
        requested; otherwise returns an object carrying the value alongside the
        requested metadata.
        """
        if not include_confidence and not include_provenance:
            return tracked.value

        projected: dict[str, Any] = {"value": tracked.value}
        if include_confidence:
            projected["confidence"] = tracked.confidence.score
        if include_provenance:
            projected["provenance"] = {
                "source_id": tracked.provenance.source_id,
                "source_type": tracked.provenance.source_type.value,
                "extraction_method": (
                    tracked.provenance.extraction_method.value
                ),
                "locator": tracked.provenance.locator,
                "raw_value": tracked.provenance.raw_value,
            }
        return projected

    def _project_collection(
        self,
        items: list[Tracked[Any]],
        include_confidence: bool,
        include_provenance: bool,
    ) -> list[Any]:
        """Project a collection field, preserving its (already sorted) order."""
        return [
            self._project_value(item, include_confidence, include_provenance)
            for item in items
        ]

    @staticmethod
    def _project_records(
        records: list[Any], include_provenance: bool
    ) -> list[dict[str, Any]]:
        """Project nested record lists (work experience, education).

        Each record's plain fields are emitted directly; the record-level
        provenance is included only when requested. Confidence at the record
        level is not part of the configured value-shaping and is omitted.
        """
        projected: list[dict[str, Any]] = []
        for record in records:
            data = record.model_dump(mode="json", exclude={"provenance", "confidence"})
            if include_provenance:
                data["provenance"] = record.model_dump(mode="json")["provenance"]
            projected.append(data)
        return projected

    # ----- helpers ------------------------------------------------------- #

    @staticmethod
    def _is_empty(value: Any) -> bool:
        """True if a projected value should be dropped under ``omit_null``.

        A value is empty when it is ``None`` or an empty list.
        """
        if value is None:
            return True
        if isinstance(value, list) and not value:
            return True
        return False

    @staticmethod
    def _should_include(field: str, fields: tuple[str, ...] | list[str]) -> bool:
        """True if a field is selected by the configuration."""
        return field in fields