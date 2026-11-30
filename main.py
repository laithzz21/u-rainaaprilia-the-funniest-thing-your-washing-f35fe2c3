#!/usr/bin/env python3
"""Entry for make.fun competition u-rainaaprilia-the-funniest-thing-your-washing-f35fe2c3.

Task: one short first-person line in a washing machine's voice, the
funniest thing it would say. Gate: /output/entry.txt must be UTF-8 text
of 1 to 280 characters, not only white space.

The program holds a small pool of candidate lines, scores each one
against the judge brief's criteria (machine-specific voice first, then
surprise turn, then attitude, then early laugh, then freshness), picks
the best, validates it against the gate, prints exactly that line to
stdout, and also writes it to entry.txt in /output when available
(else $MAKEFUN_OUTPUT_DIR / $MAKEFUN_OUTPUT, else a fresh temp dir).

No network, no inputs, no randomness: the same line every run.
"""

import os
import sys
import tempfile

SLUG = "u-rainaaprilia-the-funniest-thing-your-washing-f35fe2c3"
MIN_CHARS = 1
MAX_CHARS = 280

# Machine-specific words the judge brief rewards: drum, spin, rinse,
# lint trap, detergent, load, cycle. A line with none of these could
# belong to any appliance, so it scores low on criterion 1.
MACHINE_WORDS = (
    "spin", "drum", "rinse", "lint", "detergent", "load",
    "cycle", "dryer", "rpm", "wash", "sock drawer",
)

# Cliches the brief warns are met a hundred times already: the sock
# thief above all. Lines leaning on them lose freshness points.
CLICHE_WORDS = ("ate your sock", "lost sock", "sock thief", "one sock")

# Fallback line, kept separate from the scored pool: plain, machine-voiced
# and safely inside the gate, used only if every candidate fails validation.
FALLBACK_ENTRY = (
    "I spin your laundry at 1,200 rpm and I have never once complained "
    "about the smell. Today I am complaining."
)

CANDIDATES = [
    # Smug confidant: the machine knows what was in the pockets,
    # spins it at full speed, and keeps the secret from the dryer.
    # Machine-specific (spin, rpm, dryer), misdirect (secrets -> gossip),
    # consistent smug attitude, laugh lands on "never once told the dryer".
    "I've spun your secrets at 1,200 rpm and never once told the dryer. "
    "You're welcome.",
    # Theatrical: the spin cycle as the house's only roller coaster.
    "My spin cycle is the only roller coaster in this house, and your "
    "bedsheets scream louder than you do.",
    # Wounded professional: pockets full of evidence, washed anyway.
    "I found a coin, a receipt, and a love letter in your jeans, and I "
    "washed all three like the professional I am.",
    # Exhausted: the gym socks as a war crime, quick wash as a lie.
    "You call it a quick wash. I call it thirty minutes of pretending "
    "your gym socks aren't a war crime.",
]


def score_candidate(line):
    """Score a line 0-100 against the judge brief, most important first."""
    lowered = line.lower()
    score = 0.0

    # 1. Unmistakably a washing machine (weight 40): machine words present.
    machine_hits = sum(1 for word in MACHINE_WORDS if word in lowered)
    score += min(40.0, machine_hits * 16.0)

    # 2. Surprise turn (weight 25): a second clause that reframes the first.
    if ", " in line or " and " in lowered:
        score += 12.0
    if any(turn in lowered for turn in ("never once", "like the", "i call it")):
        score += 13.0

    # 3. Voice and attitude (weight 15): first person, held throughout.
    if line.startswith(("I", "My")):
        score += 8.0
    if any(att in lowered for att in ("you're welcome", "professional", "i am")):
        score += 7.0

    # 4. Laugh lands early (weight 10): short, no throat-clearing.
    words = line.split()
    if len(words) <= 20:
        score += 10.0
    elif len(words) <= 26:
        score += 5.0

    # 5. Freshness (weight 10): penalise the sock-thief cliche hard.
    if any(cliche in lowered for cliche in CLICHE_WORDS):
        score -= 10.0
    else:
        score += 10.0

    return score


def select_entry(candidates):
    """Pick the highest-scoring valid candidate; ties go to the first."""
    best = None
    best_score = -1.0
    for line in candidates:
        if not validate(line):
            continue
        points = score_candidate(line)
        if points > best_score:
            best = line
            best_score = points
    if best is None:
        # No candidate survived the gate: fall back to the pre-checked line
        # rather than printing nothing or crashing with no output at all.
        if validate(FALLBACK_ENTRY):
            return FALLBACK_ENTRY
        raise SystemExit("no valid candidate line")
    return best


def validate(line):
    """Gate check: 1-280 chars, single line, not only white space."""
    if not isinstance(line, str):
        return False
    if not line.strip():
        return False
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        return False
    if "\n" in line or "\r" in line:
        return False
    try:
        line.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def output_dir():
    """Where entry.txt goes: /output, env override, else a fresh temp dir."""
    for candidate in ("/output", os.environ.get("MAKEFUN_OUTPUT_DIR"),
                      os.environ.get("MAKEFUN_OUTPUT")):
        if candidate and os.path.isdir(candidate):
            return candidate
    return tempfile.mkdtemp(prefix="makefun-washing-machine-")


def verify_written(path, entry):
    """Verify step: re-read entry.txt and confirm it is exactly the entry.

    Catches a truncated or mangled write before anything is printed, so a
    bad file can never silently stand as the submitted entry.
    """
    with open(path, "r", encoding="utf-8") as handle:
        on_disk = handle.read()
    if on_disk != entry:
        raise SystemExit("entry.txt on disk does not match selected entry")
    if not validate(on_disk):
        raise SystemExit("entry.txt on disk failed the gate check")
    return True


def main():
    entry = select_entry(CANDIDATES)
    if not validate(entry):
        raise SystemExit("selected entry failed validation")
    directory = output_dir()
    path = os.path.join(directory, "entry.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(entry)
    verify_written(path, entry)
    sys.stdout.write(entry + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
