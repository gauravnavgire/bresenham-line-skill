"""Regenerate skills/bresenham-line/tests/vectors.json from the Python reference.

Run: python3 tools/make_vectors.py
"""
import json, os, sys
SKILL = os.path.join(os.path.dirname(__file__), "..", "plugins", "bresenham-line", "skills", "bresenham-line")
sys.path.insert(0, os.path.join(SKILL, "implementations", "python"))
from bresenham import first_blocker, line, supercover  # noqa: E402

LINES = [
    ("worked example from the reel, shallow, slope 3/8", (0, 0, 8, 3)),
    ("same line reversed (tie at x=4 now rounds toward the new start)", (8, 3, 0, 0)),
    ("single point", (2, 2, 2, 2)),
    ("horizontal, left to right", (0, 0, 5, 0)),
    ("horizontal, right to left", (5, 0, 0, 0)),
    ("vertical, increasing y", (0, 0, 0, 4)),
    ("vertical, decreasing y through negatives", (3, 4, 3, -1)),
    ("45 degree diagonal", (0, 0, 4, 4)),
    ("anti-diagonal", (0, 0, -3, 3)),
    ("steep, slope 7/2", (0, 0, 2, 7)),
    ("octant: -x -y shallow", (0, 0, -8, -3)),
    ("octant: +x -y shallow", (0, 0, 8, -3)),
    ("octant: -x +y shallow", (0, 0, -8, 3)),
    ("octant: +x +y steep", (0, 0, 3, 8)),
    ("octant: -x -y steep", (0, 0, -3, -8)),
    ("octant: +x -y steep", (0, 0, 3, -8)),
    ("octant: -x +y steep", (0, 0, -3, 8)),
    ("adjacent cells", (0, 0, 1, 0)),
    ("one knight move", (0, 0, 2, 1)),
    ("crosses the origin", (-4, -2, 5, 1)),
    ("guard line of sight from the reel", (1, 7, 8, 2)),
    ("larger coordinates", (-1000, 250, 1003, -499)),
]

REEL_WALLS = [[5, 4], [5, 3], [6, 3], [2, 2], [3, 2], [7, 7], [8, 8]]
LOS = [
    ("reel: guard (1,7) to hidden player (8,2), wall in the way", (1, 7, 8, 2), REEL_WALLS),
    ("reel: guard (1,7) to player in the open (8,6)", (1, 7, 8, 6), REEL_WALLS),
    ("reel: reversed, player (8,2) looking back at the guard", (8, 2, 1, 7), REEL_WALLS),
    ("adjacent cells always see each other", (0, 0, 1, 1), [[1, 0], [0, 1]]),
    ("a wall on the target cell does not block", (0, 0, 4, 0), [[4, 0]]),
    ("a wall on the start cell does not block", (0, 0, 4, 0), [[0, 0]]),
    ("wall in the middle of a straight corridor", (0, 0, 6, 0), [[3, 0]]),
    ("no walls at all", (0, 0, 9, 4), []),
    ("first of several walls is reported", (0, 0, 8, 0), [[6, 0], [2, 0], [4, 0]]),
]


def main():
    out = {
        "about": "Expected outputs for the canonical Bresenham line (integer-only, all octants, "
                 "inclusive endpoints, exact ties stay on the major axis). Regenerate with tools/make_vectors.py.",
        "lines": [],
        "line_of_sight": [],
        "supercover": [],
    }
    for name, a in LINES:
        out["lines"].append({"name": name, "from": list(a[:2]), "to": list(a[2:]),
                             "points": [list(p) for p in line(*a)]})
    for name, a, walls in LOS:
        ws = {tuple(w) for w in walls}
        hit = first_blocker(*a, lambda x, y: (x, y) in ws)
        out["line_of_sight"].append({"name": name, "from": list(a[:2]), "to": list(a[2:]), "walls": walls,
                                     "visible": hit is None, "first_blocker": list(hit) if hit else None})
    for name, a in [("diagonal through corners", (0, 0, 2, 2)), ("reel example", (0, 0, 8, 3)),
                    ("horizontal", (0, 0, 3, 0)), ("single point", (1, 1, 1, 1)), ("steep negative", (0, 0, -1, -3))]:
        out["supercover"].append({"name": name, "from": list(a[:2]), "to": list(a[2:]),
                                  "points": [list(p) for p in supercover(*a)]})
    path = os.path.join(SKILL, "tests", "vectors.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    main()
