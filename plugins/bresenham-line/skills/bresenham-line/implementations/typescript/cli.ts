// Test driver for tests/vectors.json (see tools/check_all.py). Reads commands on stdin.
import { readFileSync } from "node:fs";
import { firstBlocker, line } from "./bresenham.js";

for (const raw of readFileSync(0, "utf8").split("\n")) {
  const t = raw.trim().split(/\s+/);
  if (!t[0]) continue;
  const a = t.slice(1).map(Number);
  if (t[0] === "line") {
    console.log(line(a[0], a[1], a[2], a[3]).map(([x, y]) => `${x},${y}`).join(" "));
  } else if (t[0] === "los") {
    const walls = new Set<string>();
    for (let i = 0; i < a[4]; i++) walls.add(`${a[5 + 2 * i]},${a[6 + 2 * i]}`);
    const hit = firstBlocker(a[0], a[1], a[2], a[3], (x, y) => walls.has(`${x},${y}`));
    console.log(hit === null ? "visible" : `blocked ${hit[0]},${hit[1]}`);
  }
}
