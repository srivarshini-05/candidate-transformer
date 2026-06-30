"""Phone number normalization.

Converts loosely formatted phone numbers into canonical E.164 form (e.g.
``+919876543210``) using the ``phonenumbers`` library. Pure and deterministic:
no side effects, no exceptions raised, ``None`` on any failure.
"""

from __future__ import annotations

import phonenumbers


def normalize(value: str, region: str = "IN") -> str | None:
    """Normalize a phone number to E.164 form.

    Args:
        value: The raw phone number in any common format. Numbers may include
            spaces, dashes, parentheses, or an international ``+`` prefix.
        region: ISO 3166-1 alpha-2 region code used to interpret numbers that
            lack an international prefix. Defaults to ``"IN"``.

    Returns:
        The number in E.164 format (e.g. ``"+919876543210"``), or ``None`` if
        the input is not a string or cannot be parsed into a valid number.
    """
    if not isinstance(value, str):
        return None

    candidate = value.strip()
    if not candidate:
        return None

    try:
        parsed = phonenumbers.parse(candidate, region)
    except phonenumbers.NumberParseException:
        return None

    if not phonenumbers.is_valid_number(parsed):
        return None

    return phonenumbers.format_number(
        parsed, phonenumbers.PhoneNumberFormat.E164
    )