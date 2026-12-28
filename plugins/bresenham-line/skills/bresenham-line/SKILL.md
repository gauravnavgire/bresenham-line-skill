---
name: bresenham-line
description: Implement Bresenham's line algorithm correctly in any programming language. Integer-only grid lines for all eight octants with inclusive endpoints, plus tile-map line of sight, first-hit grid raycasts and supercover lines, with tested reference code and known expected outputs. Use when the user wants to draw or rasterize a line on a pixel or tile grid, check whether one grid cell can see another, trace a bullet, laser or ray across tiles, pick the cells between two points, or names Bresenham.
license: MIT
---

# Bresenham's line algorithm

Bresenham (1965) picks the grid cells that best approximate a straight line between two
cells, using only integer addition, subtraction and comparison. Games use it for line of
sight on tile maps, projectile paths, tile selection and drawing lines in pixel art.

This skill gives you one exact definition, a reference implementation in nine languages,
and expected outputs, so the code you write for the user is correct the first time and
its results match everyone else's.

## Workflow

1. **Find the target language and conventions.** Read the user's project: language and
   version, coordinate type, whether y grows down (screens, most tile maps) or up, how the
   project stores points, and its test framework. The algorithm does not care which way y
   grows, so never flip signs for a y-down grid.
2. **Start from the reference** in `implementations/<language>/` when one exists
   (python, javascript, typescript, java, csharp, cpp, rust, go, gdscript). Adapt names, types and
   point representation to the project's style. For any other language, port the
   canonical algorithm below line for line.
3. **Keep the contract** in the next section exactly, unless the user asks for something
   different. If they do, say which expected outputs will change.
4. **Add tests** in the project's own framework using the cases in
   [Test checklist](#test-checklist). Full data is in `tests/vectors.json`.
5. **Run the tests** and show the user the result.
6. Add a variant (line of sight, supercover, first hit) only when the user's use needs it.
   See `references/variants.md`.

## The contract

- **Input:** two integer cells `(x0, y0)` and `(x1, y1)`. Any order, any octant,
  negative values allowed.
- **Output:** cells in order from start to end, **both endpoints included**.
- **Length:** exactly `max(|x1 - x0|, |y1 - y0|) + 1` cells. A zero-length line is one cell.
- **Connectivity:** each cell differs from the previous one by at most 1 in x and 1 in y
  (8-connected). The axis with the larger span (the major axis) advances by exactly 1 every step.
- **Integer only:** no floats, no division, no rounding functions, no slope variable.
- **Tie rule:** where the ideal line passes exactly half-way between two cells, stay on
  the cell closer to the start (do not take the minor-axis step yet). This is the
  textbook `if D > 0` rule, extended to all octants. It makes `(0,0)→(8,3)` give
  `(4,1)` rather than `(4,2)`.
- **Direction matters at ties:** `A→B` and `B→A` can differ in tie cells. Reversing
  `(0,0)→(8,3)` gives `(4,2)`. That is expected. See symmetry in `references/variants.md`.

Equivalent closed form, useful for checking: with `n = max(|dx|, |dy|)`, cell `i` is
`x0 + sign(dx)·r(|dx|·i/n)`, `y0 + sign(dy)·r(|dy|·i/n)`, where `r` rounds to nearest and
rounds exact halves down.

## Canonical algorithm (all octants)

```text
function line(x0, y0, x1, y1):
    dx  =  abs(x1 - x0);   sx = (x0 < x1) ? 1 : -1
    dy  = -abs(y1 - y0);   sy = (y0 < y1) ? 1 : -1
    err = dx + dy                      # combined error term, scaled by 2
    loop:
        emit (x0, y0)
        if x0 == x1 and y0 == y1: stop
        e2 = 2 * err
        if e2 > dy: err += dy; x0 += sx    # step in x
        if e2 < dx: err += dx; y0 += sy    # step in y
```

Keep both comparisons **strict** (`>` and `<`). The common `>=` / `<=` version is also a
valid Bresenham line but breaks ties the other way, so its output will not match the
expected values here. Both `if` blocks can run in one iteration (a diagonal step); never
make the second an `else if`.

Why it works: `err` tracks, in doubled integer units, how far the current cell is from the
ideal line in both axes at once. `e2 > dy` means moving in x brings us closer; `e2 < dx`
means moving in y does. Because `dy ≤ 0 ≤ dx`, at least one step happens every iteration,
so the loop always ends.

For a single-octant explanation to show users (shallow line, `0 ≤ slope ≤ 1`), the
equivalent textbook form is:

```text
dx = x1 - x0; dy = y1 - y0; D = 2*dy - dx; y = y0
for x from x0 to x1:
    emit (x, y)
    if D > 0: y += 1; D -= 2*dx
    D += 2*dy
```

For `(0,0)→(8,3)` the decision values D before each step are `-2, 4, -6, 0, 6, -4, 2, -8, -2`.

## Porting rules

- **Integer types.** `2 * err` can overflow 32-bit integers when a span exceeds about
  2^30. Use a 64-bit error term (Java `long`, C# `long`, C/C++ `int64_t`, Rust `i64`,
  Go `int64`) when coordinates can be that large. JavaScript numbers are exact up to 2^53;
  reject non-integers with `Number.isSafeInteger`.
- **No floats anywhere.** If a port needs `Math.round`, `floor`, a slope or a division,
  it is not Bresenham. Rewrite it.
- **Integer `abs` and sign.** Write the sign test as a comparison, as above, instead of
  a float `sign()` call.
- **Iteration style.** Prefer the language's lazy form so callers can stop early without
  allocating: a generator (Python, JS/TS), an iterator struct (Rust), `IEnumerable`
  with `yield return` (C#), or a visitor callback (C++, Go, Java, C, a `Callable` in GDScript).
  Offer a list helper too.
- **Points.** Use whatever the project already uses: tuples, `[x, y]`, a record or
  struct. Do not invent a new vector class if one exists.
- **Grid bounds.** The algorithm never checks bounds. Clamp or test inside the caller
  or the `is_blocked` callback, not inside the core loop.
- `references/porting.md` has notes per language family, including shader and
  fixed-point targets.

## Game usage

- **Guard line of sight on a tile map:** walk from guard to player and stop at the first
  wall. The start and end cells are not tested, so a guard can see a player standing
  next to a wall, and a target standing in a doorway tile is still seen.
- **Bullet or laser path:** walk from shooter toward a far target and stop at the first
  cell that holds a wall or an enemy (`first_blocker`).
- **Tile selection and drawing:** cells under a drag from tile A to tile B, roads or
  rivers on a map, pixel-art line tools.
- **Field of view:** cast a line from the viewer to every cell on the perimeter of its
  view radius and mark cells visible until each line hits a wall. Simple and good
  enough for many roguelikes. See `references/variants.md` for its artifacts.
- **AI grid checks:** "can I shoot from here", "is the straight path clear", smoothing
  A* paths by skipping waypoints that have clear lines between them.

**Godot:** use `implementations/gdscript/bresenham.gd` (Godot 4, `Vector2i`). Godot 4.4 and
later also has `Geometry2D.bresenham_line(from, to)`, which follows the same tie rule and
returns the same cells; the script adds early exit, line of sight, supercover and support
for Godot 4.0 to 4.3.

When a wall must never leak at diagonal corners (two walls touching only at a corner),
use the supercover variant, not plain Bresenham.

## Line of sight variant

```text
function first_blocker(x0, y0, x1, y1, is_blocked):
    for each (x, y) in line(x0, y0, x1, y1):
        if (x, y) is the start or the end: continue
        if is_blocked(x, y): return (x, y)
    return none

has_line_of_sight = first_blocker(...) is none
```

Reference versions of `first_blocker` and `has_line_of_sight` are in every
implementation. Supercover is in the Python and GDScript references only; port it from there
or from the pseudocode in `references/variants.md`.

## Test checklist

Write these as unit tests in the user's project. Cells are `(x, y)` in output order.

| Case | From → To | Expected cells |
|---|---|---|
| Worked example | (0,0) → (8,3) | (0,0) (1,0) (2,1) (3,1) (4,1) (5,2) (6,2) (7,3) (8,3) |
| Same line reversed | (8,3) → (0,0) | (8,3) (7,3) (6,2) (5,2) (4,2) (3,1) (2,1) (1,0) (0,0) |
| Single point | (2,2) → (2,2) | (2,2) |
| Horizontal, leftward | (5,0) → (0,0) | (5,0) (4,0) (3,0) (2,0) (1,0) (0,0) |
| Vertical through negatives | (3,4) → (3,-1) | (3,4) (3,3) (3,2) (3,1) (3,0) (3,-1) |
| Diagonal | (0,0) → (4,4) | (0,0) (1,1) (2,2) (3,3) (4,4) |
| Anti-diagonal | (0,0) → (-3,3) | (0,0) (-1,1) (-2,2) (-3,3) |
| Steep | (0,0) → (2,7) | (0,0) (0,1) (1,2) (1,3) (1,4) (1,5) (2,6) (2,7) |
| Negative slope, shallow | (0,0) → (8,-3) | (0,0) (1,0) (2,-1) (3,-1) (4,-1) (5,-2) (6,-2) (7,-3) (8,-3) |
| Negative slope, steep | (0,0) → (-3,8) | (0,0) (0,1) (-1,2) (-1,3) (-1,4) (-2,5) (-2,6) (-3,7) (-3,8) |
| Crosses the origin | (-4,-2) → (5,1) | (-4,-2) (-3,-2) (-2,-1) (-1,-1) (0,-1) (1,0) (2,0) (3,0) (4,1) (5,1) |

Line of sight on the sample map with walls at (5,4) (5,3) (6,3) (2,2) (3,2) (7,7) (8,8):

| Viewer → Target | Result |
|---|---|
| (1,7) → (8,2) | blocked, first wall (5,4) |
| (1,7) → (8,6) | visible |
| (8,2) → (1,7) | blocked, first wall (6,3) |

Also test these properties on many random segments (a loop or a property-test library):

- first cell is the start and last is the end;
- length is `max(|dx|, |dy|) + 1`;
- every step moves at most 1 in each axis, and exactly 1 on the major axis;
- the output equals the closed form in [The contract](#the-contract).

All 22 line cases, 9 line of sight cases (wall on the target, wall on the start,
adjacent cells, several walls) and 5 supercover cases are in `tests/vectors.json`.
`references/testing.md` shows how to load them in a test.

## Common bugs to avoid

- Writing one octant only (works for `(0,0)→(8,3)`, wrong for `(8,3)→(0,0)` or steep lines).
- Swapping endpoints so x always increases: the output order then runs backwards for half
  the inputs, and ties flip.
- `else if` between the two steps, which forbids diagonal moves and produces 4-connected
  stairs with too many cells.
- Exclusive end point (an off-by-one that drops the target cell).
- Testing the viewer's own cell in line of sight, so a guard standing in a doorway sees nothing.
- Float slope plus rounding, which drifts on long lines and disagrees with the tests at ties.
