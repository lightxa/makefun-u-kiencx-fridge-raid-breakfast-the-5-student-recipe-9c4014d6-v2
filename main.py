#!/usr/bin/env python3
"""Fridge Raid Breakfast entry for the make.fun bounty (variant 2).

The program writes one complete recipe to ``entry.txt`` inside the
output directory: a 10-minute, high-protein breakfast a student can
cook in one pan from a basic fridge. The dish is a bread-free egg
wrap: a thin egg sheet fried over garlicky frozen veg, scattered
with cheddar, then rolled around spiced Greek yogurt and eaten by
hand, so the melty cheese and cool yogurt meet in every bite. It
differs from the first variant on purpose: no oats, no bread, no
skillet pile, a wrap you roll instead of a plate you load.

Every ingredient carries an amount, the steps run in the order
they happen, and the protein figure is an honest rough estimate
from the ingredients (2 eggs about 12 g, 100 g Greek yogurt about
10 g, 30 g cheddar about 7 g).

Everything here is standard library only, deterministic, and
offline: the same run always produces the same recipe text.
"""

import os
import sys
from pathlib import Path


ENTRY_TEXT = (
    "Morning Wrap-Up: The Fridge-Raid Egg Wrap\n"
    "10 minutes, 1 pan, about $1.60, serves 1.\n"
    "\n"
    "Ingredients: 2 eggs, 100 g Greek yogurt, 30 g grated cheddar, "
    "80 g frozen mixed veg, 1 tsp oil, salt, pepper, pinch of "
    "chilli flakes.\n"
    "\n"
    "1. Whisk the eggs with a pinch of salt and pepper until smooth; "
    "stir the yogurt with the chilli flakes.\n"
    "2. Heat the oil in a pan on medium; fry the frozen veg 2 minutes "
    "until hot and the water has cooked off.\n"
    "3. Pour the eggs over the veg, swirl to a thin layer, scatter the "
    "cheddar, and cook 2 minutes until just set.\n"
    "4. Slide the egg sheet onto a plate, spread the spiced yogurt "
    "down the middle, roll it up tight, and eat warm while the "
    "cheese is still melty.\n"
    "\n"
    "Protein: about 29 g per serving."
)

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 1000


class EntryGateError(ValueError):
    """Raised when the recipe text breaks the competition's entry gate."""


def resolve_output_dir():
    """Return the directory entry.txt belongs in.

    The harness may point us elsewhere through MAKEFUN_OUTPUT_DIR;
    otherwise the entry lands in /output.
    """
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if not chosen:
        chosen = "/output"
    return Path(chosen)


def check_gate(text):
    """Validate the recipe text against the competition gate.

    The gate allows UTF-8 text of 1 to 1000 characters, not only
    white space. The recipe must also carry what the brief asks
    for: a name, amounts for every ingredient, numbered steps in
    order, and a protein figure per serving.
    """
    if not isinstance(text, str):
        raise EntryGateError("entry must be text, not %s" % type(text).__name__)
    if not GATE_MIN_CHARS <= len(text) <= GATE_MAX_CHARS:
        raise EntryGateError(
            "entry is %d characters, gate allows %d to %d"
            % (len(text), GATE_MIN_CHARS, GATE_MAX_CHARS)
        )
    if not text.strip():
        raise EntryGateError("entry must not be only white space")
    if "Ingredients:" not in text:
        raise EntryGateError("entry must list ingredients with amounts")
    if "Protein:" not in text:
        raise EntryGateError("entry must give a protein figure per serving")
    for step in ("1.", "2.", "3.", "4."):
        if step not in text:
            raise EntryGateError("entry is missing numbered step %s" % step)
    return text


def build_entry():
    """Return the recipe text after it passes its own gate check."""
    return check_gate(ENTRY_TEXT)


def write_entry(output_dir, text):
    """Write the validated recipe to entry.txt under output_dir."""
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    target_file = target_dir / "entry.txt"
    target_file.write_text(text + "\n", encoding="utf-8")
    return target_file


def summarise(text):
    """Return a short human-readable summary of the finished entry."""
    return "%d characters, %d lines" % (len(text), text.count("\n") + 1)


def main(argv=None):
    """Build the entry, check it, write it, and report what happened."""
    del argv  # no command line arguments are used
    try:
        text = build_entry()
        target = write_entry(resolve_output_dir(), text)
    except EntryGateError as problem:
        print("gate check failed: %s" % problem, file=sys.stderr)
        return 1
    print("wrote %s (%s)" % (target, summarise(text)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
