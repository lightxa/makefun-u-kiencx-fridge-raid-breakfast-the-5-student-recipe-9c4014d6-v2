"""Fridge-raid breakfast wrap: check a one-pan egg wrap recipe, then write it out.

The recipe card itself lives in this module as a list of lines. Before
anything reaches disk, a small checker walks the card and insists it looks
like a finished recipe: short enough for the brief, real UTF-8, an
ingredients line that actually carries amounts, four numbered steps in
order, and a protein figure at the end. A card that fails any of those
checks never gets written.
"""

import os
import re
import sys
from pathlib import Path


RECIPE_LINES = [
    "Morning Wrap-Up: The Fridge-Raid Egg Wrap",
    "10 minutes, 1 pan, about $1.60, serves 1.",
    "",
    "Ingredients: 2 eggs, 100 g Greek yogurt, 30 g grated cheddar, "
    "80 g frozen mixed veg, 1 tsp oil, salt, pepper, pinch of chilli flakes.",
    "",
    "1. Whisk the eggs with a pinch of salt and pepper until smooth; "
    "stir the yogurt with the chilli flakes.",
    "2. Heat the oil in a pan on medium; fry the frozen veg 2 minutes "
    "until hot and the water has cooked off.",
    "3. Pour the eggs over the veg, swirl to a thin layer, scatter the "
    "cheddar, and cook 2 minutes until just set.",
    "4. Slide the egg sheet onto a plate, spread the spiced yogurt down "
    "the middle, roll it up tight, and eat warm while the cheese is "
    "still melty.",
    "",
    "Protein: about 29 g per serving.",
]

ENTRY_TEXT = "\n".join(RECIPE_LINES)

STEP_PATTERN = re.compile(r"^(\d+)\.\s+(.+)$")
PROTEIN_PATTERN = re.compile(r"Protein:\s*about\s+(\d+)\s*g", re.IGNORECASE)


class RecipeCard:
    """One recipe card together with the checks it must clear to be published."""

    def __init__(self, text):
        self.text = text
        self.lines = text.split("\n")

    def _fail(self, why):
        raise ValueError("recipe check failed: " + why)

    def check_size(self):
        if not self.text.strip():
            self._fail("the card is blank")
        if not 1 <= len(self.text) <= 1000:
            self._fail("the card must be between 1 and 1000 characters")

    def check_encoding(self):
        try:
            self.text.encode("utf-8")
        except UnicodeEncodeError as exc:
            self._fail("the card is not valid UTF-8 (%s)" % exc)

    def check_ingredients(self):
        for line in self.lines:
            if line.startswith("Ingredients:"):
                if any(ch.isdigit() for ch in line):
                    return
                self._fail("the ingredients line carries no amounts")
        self._fail("no ingredients line found")

    def check_steps(self):
        found = []
        for line in self.lines:
            match = STEP_PATTERN.match(line)
            if match:
                found.append(int(match.group(1)))
        if found != [1, 2, 3, 4]:
            self._fail("the numbered steps must run 1, 2, 3, 4 in order")

    def check_protein(self):
        if not PROTEIN_PATTERN.search(self.text):
            self._fail("no protein figure found")

    def validate(self):
        for check in (
            self.check_size,
            self.check_encoding,
            self.check_ingredients,
            self.check_steps,
            self.check_protein,
        ):
            check()
        return True


def output_folder():
    """Resolve where entry.txt goes, creating the folder if needed."""
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    folder = Path(raw)
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def main():
    card = RecipeCard(ENTRY_TEXT)
    try:
        card.validate()
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    target = output_folder() / "entry.txt"
    target.write_text(ENTRY_TEXT, encoding="utf-8")
    print(
        "wrote %s (%d characters, %d lines)"
        % (target, len(ENTRY_TEXT), len(RECIPE_LINES))
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
