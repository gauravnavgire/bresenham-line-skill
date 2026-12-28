# Variants

Read this when the user needs more than a plain line: visibility, hits, corner-safe
walls, field of view, or symmetric results.

## Line of sight (tile map)

Semantics used by every reference implementation:

- Walk the canonical line from viewer to target.
- Skip the start cell (the viewer stands there) and the end cell (the target may be a
  solid tile, such as an enemy or a door).
- Return the first cell for which `is_blocked(x, y)` is true, or none.

Options to offer when the game needs them:

| Need | Change |
|---|---|
| "Seeing the wall" counts as seeing the target tile | also test the end cell |
| Range limit | stop after `max_steps` cells, or compare squared distance first |
| Semi-transparent tiles (smoke, glass) | accumulate an opacity value and stop when it passes 1 |
| Line passes between two diagonal walls | use supercover, or block when both side cells of a diagonal step are walls |

The diagonal leak: plain Bresenham steps from `(x, y)` to `(x+1, y+1)` without touching
`(x+1, y)` or `(x, y+1)`. If both of those are walls, the line squeezes through a gap
that looks closed. Check for it inside the walk:

```text
prev = start
for each cell c after start:
    if c.x != prev.x and c.y != prev.y:               # diagonal step
        if is_blocked(c.x, prev.y) and is_blocked(prev.x, c.y): return (c.x, prev.y)
    if c is not the end and is_blocked(c): return c
    prev = c
```

## First hit (projectiles, lasers, hitscan)

Same as `first_blocker`, but test the end cell as well and test against whatever can be
hit (walls, units). To shoot "through" a target to the edge of the map, extend the end
point: `end = start + (target - start) * k` with an integer `k` big enough to leave the
map, then stop when the walk leaves the bounds.

## Supercover

Every cell the segment between the two cell centres touches, including both side cells
where it passes exactly through a grid corner. It returns more cells than Bresenham and
moves 4-connected except at exact corners. Use it when a line must never slip between
walls, or for "which tiles did this beam touch".

```text
function supercover(x0, y0, x1, y1):
    nx = abs(x1 - x0); ny = abs(y1 - y0)
    sx = (x1 > x0) ? 1 : -1;  sy = (y1 > y0) ? 1 : -1
    x = x0; y = y0; emit (x, y)
    ix = 0; iy = 0
    while ix < nx or iy < ny:
        decision = (1 + 2*ix) * ny - (1 + 2*iy) * nx
        if decision == 0:          # exactly through a corner
            emit (x + sx, y); emit (x, y + sy)
            x += sx; y += sy; ix += 1; iy += 1
        else if decision < 0:      # crosses a vertical grid line first
            x += sx; ix += 1
        else:                      # crosses a horizontal grid line first
            y += sy; iy += 1
        emit (x, y)
```

For a 4-connected line that does not add both corner cells, replace the corner branch
with a single x step (or a single y step; pick one and keep it). The Python reference
`supercover` was checked against exact segment and square intersection for all endpoints
in a 15 by 15 window.

## Symmetry

`line(A, B)` and `line(B, A)` contain the same cells except where a tie happens. When
visibility must be symmetric (if A sees B then B sees A), either:

- order the endpoints the same way every time (for example the lexicographically
  smaller cell first), walk, and reverse the result if needed; or
- call it visible only when both directions are clear (stricter), or when either is
  (more permissive).

Say which rule you used. Changing it changes the expected outputs of the reversed cases.

## Field of view by ray casting

Cast `line(viewer, p)` to every cell `p` on the square (or circle) of radius `r` around
the viewer. Mark each cell visible until the walk reaches a blocking cell; mark that wall
visible too and stop. Known artifacts: some floor cells next to walls flicker in and
out, and pillars cast uneven shadows. If the user cares, suggest symmetric shadowcasting
instead and keep Bresenham for single-target checks.

## Thick lines and anti-aliasing

Bresenham draws one-cell-wide lines. For a thick line, step along the major axis and
draw a perpendicular run of cells at each step, or draw a filled polygon. For smooth
anti-aliased lines on screens, use Xiaolin Wu's algorithm instead; it needs fractional
intensity, so it is not integer-only.
