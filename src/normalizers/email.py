"""Email address normalization.

Trims surrounding whitespace, lowercases, and validates a basic email shape
using only the standard library. Pure and deterministic; returns ``None`` for
anything that is not a plausibly valid address.
"""

from __future__ import annotations

import re

# Basic, pragmatic email pattern: one "@", a non-empty local part with no
# whitespace, and a domain containing at least one dot with a 2+ char TLD.
# Intentionally not RFC 5322-exhaustive; it rejects the obviously malformed
# while staying readable and deterministic.
_EMAIL_RE = re.compile(
    r"^[^@\s]+@[^@\s]+\.[^@\s.]{2,}$"
)


def normalize(value: str) -> str | None:
    """Normalize an email address.

    Args:
        value: The raw email address, possibly with surrounding whitespace and
            mixed casing.

    Returns:
        The trimmed, lowercased address if it matches a basic email shape, or
        ``None`` if the input is not a string or is not a valid address.
    """
    if not isinstance(value, str):
        return None

    candidate = value.strip().lower()
    if not _EMAIL_RE.match(candidate):
        return None

    return candidate