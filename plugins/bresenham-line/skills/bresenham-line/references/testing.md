# Testing a port

## Load the shared vectors

`tests/vectors.json` has three arrays:

```json
{
  "lines":         [{"name": "...", "from": [0,0], "to": [8,3], "points": [[0,0], [1,0], ...]}],
  "line_of_sight": [{"name": "...", "from": [1,7], "to": [8,2], "walls": [[5,4], ...],
                     "visible": false, "first_blocker": [5,4]}],
  "supercover":    [{"name": "...", "from": [0,0], "to": [2,2], "points": [...]}]
}
```

Copy the file into the project's test fixtures (or inline the cases if the project
avoids fixtures) and write one parameterized test per array. Example with pytest:

```python
import json, pathlib, pytest
from mygame.grid import line, first_blocker

V = json.loads(pathlib.Path(__file__).with_name("vectors.json").read_text())

@pytest.mark.parametrize("c", V["lines"], ids=lambda c: c["name"])
def test_line(c):
    assert [list(p) for p in line(*c["from"], *c["to"])] == c["points"]

@pytest.mark.parametrize("c", V["line_of_sight"], ids=lambda c: c["name"])
def test_los(c):
    walls = {tuple(w) for w in c["walls"]}
    hit = first_blocker(*c["from"], *c["to"], lambda x, y: (x, y) in walls)
    assert (list(hit) if hit else None) == c["first_blocker"]
```

The same shape works with JUnit `@ParameterizedTest` + `@MethodSource`, xUnit
`[Theory]` + `[MemberData]`, Jest/Vitest `test.each`, Go table tests, Rust tests that
read the file with `include_str!` and `serde_json` (or inline arrays when the project
has no serde), Catch2 or GoogleTest in C++, and GUT or gdUnit4 in Godot (or a
`SceneTree` script run with `godot --headless --script`, like `implementations/gdscript/cli.gd`).

## Property checks

Exact vectors catch tie-rule mistakes; properties catch octant and loop bugs. On a few
hundred random segments with coordinates in about -60..60:

1. `points[0] == start` and `points[-1] == end`.
2. `len(points) == max(|dx|, |dy|) + 1`.
3. Each step: `|Δx| ≤ 1`, `|Δy| ≤ 1`, and the major axis changes by exactly 1.
4. Closed form: cell `i` equals `start + sign(d) * round_half_down(|d| * i / n)` per axis,
   computed with exact integers or rationals, never floats. In integers:
   `round_half_down(a / n) = (2*a + n - 1) // (2*n)` for `a, n ≥ 0`.

If 1–3 pass and 4 fails only at some cells, the tie rule is reversed (`>=`/`<=` used
instead of `>`/`<`).

## Cross-language harness in this repository

The repository that ships this skill has `tools/check_all.py`, which builds each
reference implementation, feeds it the vectors plus 400 random segments through a small
stdin driver (`cli.*` in each folder), and compares the output with an independent
definition. GDScript needs a Godot 4 binary on `PATH` (or in `GODOT`). It is for maintaining the skill; user projects do not need it.
