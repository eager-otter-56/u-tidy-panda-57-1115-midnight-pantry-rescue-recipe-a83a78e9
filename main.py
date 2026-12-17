#!/usr/bin/env python3
"""Midnight Pantry Rescue Recipe: write the tournament-winning recipe card."""

import argparse
import os
import tempfile
from pathlib import Path

MAX_CHARS = 1000

ENTRY = (
    "Ingredients\n"
    "- 100\u202fg instant ramen (flavor packet discarded)\n"
    "- \xbd\u202fcup canned mixed beans, drained and rinsed\n"
    "- 2\u202fTbsp soy sauce\n"
    "- 1\u202ftsp red\u2011pepper chili flakes\n"
    "- 1\u202fTbsp unsalted butter\n"
    "- pinch smoked paprika\n"
    "Method\n"
    "1. Bring 2\u202fcups water to a rolling boil in a small pot.\n"
    "2. Add ramen noodles, stir, cook exactly 2\u202fmin until just tender.\n"
    "3. Toss in beans, soy sauce, chili flakes, smoked paprika; simmer 1\u202fmin, letting flavors meld.\n"
    "4. Remove from heat, whisk in butter until glossy.\n"
    "5. Transfer to a bowl, let sit 30\u202fs for steam to finish cooking noodles.\n"
    "6. Optional garnish: extra chili flakes or a drizzle of sesame oil.\n"
    "Pro tip\n"
    "Stir in a teaspoon of cold brew coffee or espresso; the bitterness balances salt and adds a midnight\u2011rich umami boost you won\u2019t expect."
)


def validate(entry: str) -> None:
    """Fail loudly rather than emit an entry the gate would reject."""
    if not entry.strip():
        raise ValueError("entry is empty")
    if len(entry) > MAX_CHARS:
        raise ValueError(f"entry is {len(entry)} chars, limit is {MAX_CHARS}")
    if "\n" not in entry:
        raise ValueError("entry must be a multi-line recipe card")
    for section in ("Ingredients", "Method", "Pro tip"):
        if section not in entry:
            raise ValueError(f"entry is missing the {section!r} section")


def write_atomic(out: Path, text: str) -> None:
    """Write via a temp file in the same directory so readers never see a
    partial entry, and preserve the exact text (no added trailing newline)."""
    out.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=out.parent, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        os.replace(tmp, out)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "output" / "entry.txt",
        help="where to write the entry (default: output/entry.txt beside main.py)",
    )
    args = parser.parse_args()
    validate(ENTRY)
    write_atomic(args.output, ENTRY)
    print(f"wrote {args.output} ({len(ENTRY)} chars, {ENTRY.count(chr(10)) + 1} lines)")


if __name__ == "__main__":
    main()
