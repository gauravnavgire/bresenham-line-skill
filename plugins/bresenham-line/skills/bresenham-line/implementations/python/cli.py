"""Test driver for the shared vectors: reads commands on stdin, one per line.

  line x0 y0 x1 y1                 -> "x,y x,y ..."
  los x0 y0 x1 y1 n wx1 wy1 ...    -> "visible" or "blocked x,y"
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bresenham import first_blocker, line  # noqa: E402

for raw in sys.stdin:
    t = raw.split()
    if not t:
        continue
    a = [int(v) for v in t[1:]]
    if t[0] == "line":
        print(" ".join(f"{x},{y}" for x, y in line(*a[:4])))
    elif t[0] == "los":
        n = a[4]
        walls = {(a[5 + 2 * i], a[6 + 2 * i]) for i in range(n)}
        hit = first_blocker(*a[:4], lambda x, y: (x, y) in walls)
        print("visible" if hit is None else f"blocked {hit[0]},{hit[1]}")
