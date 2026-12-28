"""Bresenham's line algorithm: integer-only grid lines for all octants.

Reference implementation for the bresenham-line skill. Pure standard library.

    >>> line(0, 0, 8, 3)
    [(0, 0), (1, 0), (2, 1), (3, 1), (4, 1), (5, 2), (6, 2), (7, 3), (8, 3)]
"""
from typing import Callable, Iterator, List, Optional, Tuple

Point = Tuple[int, int]


def iter_line(x0: int, y0: int, x1: int, y1: int) -> Iterator[Point]:
    """Yield every grid cell from (x0, y0) to (x1, y1), both endpoints included.

    Works in all eight octants, uses integer arithmetic only, and yields
    max(|dx|, |dy|) + 1 cells, each one step (8-connected) from the last.
    """
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy  # error term, scaled by 2 compared with the textbook D
    while True:
        yield (x0, y0)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 > dy:  # step in x (strict: at an exact tie, stay on the major axis)
            err += dy
            x0 += sx
        if e2 < dx:  # step in y (strict, same tie rule)
            err += dx
            y0 += sy


def line(x0: int, y0: int, x1: int, y1: int) -> List[Point]:
    """Return the cells of the line as a list (see iter_line)."""
    return list(iter_line(x0, y0, x1, y1))


def first_blocker(
    x0: int, y0: int, x1: int, y1: int, is_blocked: Callable[[int, int], bool]
) -> Optional[Point]:
    """Walk from (x0, y0) toward (x1, y1) and return the first blocking cell.

    The start and end cells are not tested: the viewer stands in the first,
    and the target (a player, an enemy) may occupy the last. Returns None
    when nothing in between blocks the line.
    """
    for x, y in iter_line(x0, y0, x1, y1):
        if (x, y) == (x0, y0) or (x, y) == (x1, y1):
            continue
        if is_blocked(x, y):
            return (x, y)
    return None


def has_line_of_sight(
    x0: int, y0: int, x1: int, y1: int, is_blocked: Callable[[int, int], bool]
) -> bool:
    """True when no cell strictly between the endpoints blocks the line."""
    return first_blocker(x0, y0, x1, y1, is_blocked) is None


def supercover(x0: int, y0: int, x1: int, y1: int) -> List[Point]:
    """Every cell the segment between the two cell centres touches.

    Unlike Bresenham this never skips a corner: where the segment passes
    exactly through a grid corner, both side cells are included. Use it for
    walls that must not leak at diagonals or for "did the bullet touch X".
    """
    nx, ny = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x1 > x0 else -1
    sy = 1 if y1 > y0 else -1
    x, y = x0, y0
    out = [(x, y)]
    ix = iy = 0
    while ix < nx or iy < ny:
        decision = (1 + 2 * ix) * ny - (1 + 2 * iy) * nx
        if decision == 0:  # passes exactly through a corner
            out.append((x + sx, y))
            out.append((x, y + sy))
            x += sx
            y += sy
            ix += 1
            iy += 1
        elif decision < 0:  # crosses a vertical grid line first
            x += sx
            ix += 1
        else:  # crosses a horizontal grid line first
            y += sy
            iy += 1
        out.append((x, y))
    return out
