"""One Image Prompt That Always Works -- make.fun entry.

The program writes a two-line text to /output/entry.txt:

  line 1: a reusable image-generation prompt that can be pointed at any
          subject -- replace [subject] with whatever you want pictured.
  line 2: the one concrete visual detail the prompt forces.

Why this prompt works for any subject
--------------------------------------
Most "universal" prompts fail because they lean on a prop the subject may
not have (a window, a mug, a street) or on generic quality words the judge
penalises (beautiful, stunning, realistic, 8k, masterpiece). Light is the
one thing every scene already has. A single low shaft of golden-hour sun
falls on a portrait, a landscape, a product shot, an animal or a building
exactly the same way, and it gives the image model one unmistakable thing
to render: dust motes drifting in the beam. That is a small, concrete,
believable detail a real scene would show -- not a vibe word -- and it is
what makes the picture specific instead of generic.

The whole two-line entry is 137 characters, inside the 140-character gate
for /output/entry.txt (prompt line 83, detail line 53, one newline).

Pure standard library, no network, no files read from outside this repo.
Run it the way the grader does:

    python3 -P -s main.py            # writes /output/entry.txt
    python3 -P -s main.py --demo     # show the prompt filled for 5 subjects
    python3 -P -s main.py --out path # write the entry somewhere else
"""

import argparse
import os
import sys

# The reusable prompt. [subject] is the slot the user fills in; the rest of
# the line is fixed, so the same prompt works for any subject.
PROMPT = (
    "[subject] in one low shaft of golden-hour sun, "
    "dust motes drifting through the beam"
)

# The one concrete visual detail the prompt forces, stated plainly.
DETAIL = "Dust motes drifting in a single shaft of low sunlight"

# The gate: the whole entry file must be 1-140 characters.
MAX_TOTAL_CHARS = 140

# Generic quality words the judge penalises; the entry uses none of them.
BANNED_WORDS = (
    "beautiful",
    "stunning",
    "realistic",
    "highly detailed",
    "8k",
    "masterpiece",
)

# Five very different subjects, used by --demo to prove the prompt is
# genuinely reusable instead of tuned to one kind of scene.
DEMO_SUBJECTS = (
    "an old fisherman mending his net",
    "a red panda in a bamboo grove",
    "a rainy Tokyo side street at dusk",
    "a bowl of ramen on a wooden counter",
    "a brass pocket watch on a desk",
)

DEFAULT_OUTPUT = "/output/entry.txt"


def build_entry(subject=None):
    """Return the two-line entry text, optionally with the slot filled."""
    prompt = PROMPT
    if subject:
        prompt = prompt.replace("[subject]", subject)
    # Strip defensively: a trailing newline would count against the
    # 140-character gate and break the exactly-two-lines rule.
    return (prompt + "\n" + DETAIL).rstrip("\n")


def validate(text):
    """Check the entry against the competition's gate and judge criteria.

    Returns a list of problems; an empty list means the entry is valid.
    """
    problems = []
    if not text or not text.strip():
        problems.append("entry is empty or only whitespace")
    if len(text) > MAX_TOTAL_CHARS:
        problems.append(
            "entry is %d characters, over the %d-character gate"
            % (len(text), MAX_TOTAL_CHARS)
        )
    lines = text.split("\n")
    if len(lines) != 2:
        problems.append("entry must be exactly two lines, found %d" % len(lines))
    elif len(lines[0]) > MAX_TOTAL_CHARS:
        problems.append("prompt line is over 140 characters")
    lowered = text.lower()
    # Check banned words per line, so a violation is pinned to the line
    # that carries it instead of blamed on the entry as a whole.
    for index, line in enumerate(lines):
        for word in BANNED_WORDS:
            if word in line.lower():
                problems.append(
                    "banned generic word on line %d: %r" % (index + 1, word)
                )
    # The detail line must name the same concrete detail the prompt
    # forces ("dust motes"); a detail line about anything else would
    # mean the prompt and the detail disagree with each other.
    if len(lines) == 2 and "dust motes" not in lines[1].lower():
        problems.append(
            "detail line must name the concrete detail the prompt forces"
        )
    return problems


def fill(subject):
    """Fill the prompt's slot with one subject (demo helper)."""
    return PROMPT.replace("[subject]", subject)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the one-image-prompt entry to /output/entry.txt."
    )
    parser.add_argument(
        "--out",
        default=DEFAULT_OUTPUT,
        help="where to write the entry (default: %(default)s)",
    )
    parser.add_argument(
        "--subject",
        default=None,
        help="fill the [subject] slot before writing",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="print the prompt filled for five very different subjects",
    )
    args = parser.parse_args(argv)

    if args.demo:
        for subject in DEMO_SUBJECTS:
            print(fill(subject))
            print("  -> forces: " + DETAIL)
        return 0

    text = build_entry(args.subject)
    problems = validate(text)
    if problems:
        for problem in problems:
            print("error: " + problem, file=sys.stderr)
        return 1

    out_dir = os.path.dirname(os.path.abspath(args.out))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(text)

    lines = text.split("\n")
    print("wrote %s (%d characters total)" % (args.out, len(text)))
    print("line 1 (%d chars): %s" % (len(lines[0]), lines[0]))
    print("line 2 (%d chars): %s" % (len(lines[1]), lines[1]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
