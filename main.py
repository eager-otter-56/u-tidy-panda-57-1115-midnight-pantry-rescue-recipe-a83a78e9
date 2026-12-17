#!/usr/bin/env python3
"""Midnight Pantry Rescue Recipe - make.fun text micro entry.

Writes the tournament-winning recipe card to entry.txt.
Stdlib only; the entry text is embedded below and no external
files are read at runtime.
"""
import argparse
import os
import sys
import tempfile
from pathlib import Path

ENTRY = 'Ingredients\n- 100\u202fg instant ramen (flavor packet discarded)\n- ½\u202fcup canned mixed beans, drained and rinsed\n- 2\u202fTbsp soy sauce\n- 1\u202ftsp red‑pepper chili flakes\n- 1\u202fTbsp unsalted butter\n- pinch smoked paprika\nMethod\n1. Bring 2\u202fcups water to a rolling boil in a small pot.\n2. Add ramen noodles, stir, cook exactly 2\u202fmin until just tender.\n3. Toss in beans, soy sauce, chili flakes, smoked paprika; simmer 1\u202fmin, letting flavors meld.\n4. Remove from heat, whisk in butter until glossy.\n5. Transfer to a bowl, let sit 30\u202fs for steam to finish cooking noodles.\n6. Optional garnish: extra chili flakes or a drizzle of sesame oil.\nPro tip\nStir in a teaspoon of cold brew coffee or espresso; the bitterness balances salt and adds a midnight‑rich umami boost you won’t expect.'
MAX_CHARS = 1000


def resolve_output(arg_output):
    """Return the entry.txt path honouring --output / MAKEFUN_OUTPUT_DIR."""
    if arg_output:
        p = Path(arg_output)
        # Accept either a directory or an explicit file path.
        if p.suffix == ".txt" or p.is_file():
            return p
        return p / "entry.txt"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return Path(out_dir) / "entry.txt"


def validate(text):
    """Gate checks: length, decoded line breaks, recipe-card sections."""
    problems = []
    if not text.strip():
        problems.append("entry is empty")
    if len(text) > MAX_CHARS:
        problems.append(f"entry too long: {len(text)} > {MAX_CHARS} chars")
    if "\u23ce" in text:
        problems.append("undecoded line-break marker in entry")
    if "\n" not in text:
        problems.append("entry must be a multi-line recipe card")
    for section in ("Ingredients", "Method", "Pro tip"):
        if section not in text.splitlines():
            problems.append(f"missing section heading: {section}")
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", dest="input", default=None,
                        help="Accepted for starter-contract compatibility; unused.")
    parser.add_argument("--output", dest="output", default=None,
                        help="Output directory, or explicit entry.txt path.")
    args = parser.parse_args(argv)

    problems = validate(ENTRY)
    if problems:
        for problem in problems:
            print(f"invalid entry: {problem}", file=sys.stderr)
        return 1

    dest = resolve_output(args.output)
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Write atomically so a partial entry.txt is never left behind,
    # then read back and verify the exact text landed on disk.
    fd, tmp_name = tempfile.mkstemp(dir=dest.parent, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(ENTRY)
        os.replace(tmp_name, dest)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    if dest.read_text(encoding="utf-8") != ENTRY:
        print(f"read-back mismatch at {dest}", file=sys.stderr)
        return 1
    print(f"wrote {dest}: {len(ENTRY)} chars, {ENTRY.count(chr(10)) + 1} lines")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
