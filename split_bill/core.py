"""Core logic for splitting a bill. All money is handled in integer cents."""

import re

_AMOUNT_RE = re.compile(r"^(\d+)(?:[.,](\d{1,2}))?$")


def parse_amount(text):
    """Convert "12,50", "12.5" or "12" into cents (int).

    Raises ValueError for empty, negative, malformed amounts or more than
    two decimals.
    """
    match = _AMOUNT_RE.match(text.strip())
    if not match:
        raise ValueError(f"Importe no válido: {text!r}")
    euros, decimals = match.groups()
    decimals = (decimals or "").ljust(2, "0")
    return int(euros) * 100 + int(decimals)


def split(total, people):
    """Split `total` cents among `people`.

    Returns a dict {name: cents}. Leftover cents (when the total does not
    divide evenly) go one each to the first people in the list, so the
    shares always add up exactly to the total.
    """
    if total < 0:
        raise ValueError("El total no puede ser negativo")
    if not people:
        raise ValueError("Hace falta al menos una persona")
    if len(set(people)) != len(people):
        raise ValueError("Hay nombres repetidos")
    base, remainder = divmod(total, len(people))
    return {
        name: base + (1 if i < remainder else 0)
        for i, name in enumerate(people)
    }


def format_euros(cents):
    """Format cents as "12,50 €"."""
    sign = "-" if cents < 0 else ""
    euros, rest = divmod(abs(cents), 100)
    return f"{sign}{euros},{rest:02d} €"
