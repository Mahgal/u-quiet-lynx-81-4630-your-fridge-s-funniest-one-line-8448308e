"""Your fridge's funniest one-line complaint about you.

Gate: /output/entry.txt, UTF-8, 1..280 characters, one
line (a line end counts as a character, so none is
written). The judge's points, in order: funny, then
human, then original; an entry that is not a complaint
a fridge would make about its owner loses to any that is.

The winner is built from the two rituals every fridge
endures. First the midnight stare: the owner opens the
door and waits for the leftovers to introduce themselves,
closes it, and returns five minutes later hoping the
fridge has become a restaurant. Then the tenant: a
yogurt from March still living inside, rent-free,
judging both of them. The stare is the human part, the
restaurant hope is the funny part, and the judging
yogurt is the original image the line ends on.

Candidates are scored on those beats and the winner is
written deterministically. --selftest audits the gate,
the beat order, and that the winner beats the pool.
"""

import os
import sys

LIMIT = 280

CANDIDATES = [
    (
        "You open me at midnight and stare like the "
        "leftovers might introduce themselves, close "
        "me, then return five minutes later hoping I "
        "became a restaurant, while that expired March "
        "yogurt still lives here rent-free, judging us both."
    ),
    (
        "You buy kale like a new person every Sunday "
        "and let it die behind the cheese like the old "
        "person you actually are."
    ),
    (
        "I keep your food cold and your secrets colder, "
        "yet you still blame me when the milk you "
        "ignored for a month turns on you."
    ),
    (
        "Every night you visit me for a snack you swore "
        "you did not want, then act surprised I "
        "remember."
    ),
    (
        "You call me empty with three shelves of "
        "leftovers, because none of them is the snack "
        "you are pretending to look for."
    ),
]

# (needle, weight, why it earns its place)
BEATS = [
    ("open me at midnight and stare", 6,
     "the human ritual every fridge endures"),
    ("leftovers might introduce themselves", 6,
     "the stare, pictured exactly"),
    ("hoping I became a restaurant", 6,
     "the funny hope behind the second visit"),
    ("March yogurt still lives here rent-free", 6,
     "the tenant only a fridge could complain about"),
    ("judging us both", 5, "original close: owner and fridge, judged"),
]


def score(line):
    points = 0
    for needle, weight, _why in BEATS:
        if needle in line:
            points += weight
    if len(line) > LIMIT or "\n" in line or "  " in line:
        points -= 100
    if line.endswith("judging us both."):
        points += 3
    return points


def choose():
    ranked = sorted(
        enumerate(CANDIDATES),
        key=lambda pair: (-score(pair[1]), pair[0]),
    )
    return CANDIDATES[ranked[0][0]]


TEXT = choose()


def audit(text):
    problems = []
    if not 1 <= len(text) <= LIMIT:
        problems.append(f"length {len(text)} outside 1..{LIMIT}")
    if text != text.strip() or "\n" in text or "  " in text:
        problems.append("not one clean line")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("not valid UTF-8")
    for needle, _weight, _why in BEATS:
        if needle not in text:
            problems.append(f"missing beat: {needle}")
    if score(text) < max(score(c) for c in CANDIDATES):
        problems.append("chosen line is not the pool winner")
    positions = [text.find(needle) for needle, _w, _y in BEATS]
    if positions != sorted(positions):
        problems.append(f"beats out of order: {positions}")
    if len(text.encode("utf-8")) > LIMIT:
        problems.append("UTF-8 byte length over the cap")
    return problems


def output_path():
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(directory, "entry.txt")


def main(argv):
    if "--selftest" in argv:
        problems = audit(TEXT)
        assert not problems, problems
        print(f"selftest ok ({len(TEXT)}/{LIMIT} chars, "
              f"score {score(TEXT)})")
        return 0
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(TEXT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
