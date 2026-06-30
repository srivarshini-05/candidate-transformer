"""Date normalization.

Parses loosely formatted dates and emits a canonical string: ``YYYY-MM`` when a
month is present, or ``YYYY`` when only a year could be determined. Uses
``python-dateutil`` for flexible parsing. Pure and deterministic; returns
``None`` on failure and never raises.
"""

from __future__ import annotations

import datetime as _dt

from dateutil import parser as _parser


# Two probe defaults whose month and year differ. Parsing the input against
# each lets us detect which components the input actually supplied: if a
# component is the same across both results, the input specified it; if it
# differs, dateutil filled it from the default.
_PROBE_A = _dt.datetime(1900, 1, 1)
_PROBE_B = _dt.datetime(1901, 6, 15)


def normalize(value: str) -> str | None:
    """Normalize a date to ``YYYY-MM`` or ``YYYY``.

    Args:
        value: A raw date string such as ``"Jan 2024"``, ``"January 2024"``,
            ``"01/2024"``, ``"2024-01"``, or ``"2024"``.

    Returns:
        ``"YYYY-MM"`` if a month was present, ``"YYYY"`` if only a year could
        be determined, or ``None`` if the input is not a string or cannot be
        parsed.
    """
    if not isinstance(value, str):
        return None

    candidate = value.strip()
    if not candidate:
        return None

    try:
        result_a = _parser.parse(candidate, default=_PROBE_A)
        result_b = _parser.parse(candidate, default=_PROBE_B)
    except (ValueError, OverflowError, TypeError):
        return None

    # Year must be supplied by the input (stable across differing defaults).
    if result_a.year != result_b.year:
        return None

    year = result_a.year
    month_present = result_a.month == result_b.month

    if month_present:
        return f"{year:04d}-{result_a.month:02d}"
    return f"{year:04d}"