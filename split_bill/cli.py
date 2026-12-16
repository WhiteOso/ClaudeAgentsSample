"""Command-line interface: python -m split_bill TOTAL NAME [NAME ...]"""

import sys

from split_bill.core import format_euros, parse_amount, split

USAGE = "Uso: python -m split_bill TOTAL NOMBRE [NOMBRE ...]"


def main(argv=None):
    """Run the CLI. `argv` excludes the program name. Returns an exit code."""
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) < 2:
        print(USAGE, file=sys.stderr)
        return 2
    amount, *people = argv
    try:
        shares = split(parse_amount(amount), people)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2
    for name, cents in shares.items():
        print(f"{name}: {format_euros(cents)}")
    return 0
