// Bresenham's line algorithm: integer-only grid lines for all octants.
// Reference implementation for the bresenham-line skill (TypeScript, no dependencies).
//
//   line(0, 0, 8, 3) // [[0,0],[1,0],[2,1],[3,1],[4,1],[5,2],[6,2],[7,3],[8,3]]

export type Point = readonly [x: number, y: number];
export type IsBlocked = (x: number, y: number) => boolean;

/** Every grid cell from (x0, y0) to (x1, y1), both endpoints included. Integers only. */
export function* iterLine(x0: number, y0: number, x1: number, y1: number): Generator<Point> {
  for (const v of [x0, y0, x1, y1]) {
    if (!Number.isSafeInteger(v)) throw new TypeError(`bresenham: ${v} is not an integer`);
  }
  const dx = Math.abs(x1 - x0);
  const sx = x0 < x1 ? 1 : -1;
  const dy = -Math.abs(y1 - y0);
  const sy = y0 < y1 ? 1 : -1;
  let err = dx + dy;
  for (;;) {
    yield [x0, y0];
    if (x0 === x1 && y0 === y1) return;
    const e2 = 2 * err;
    if (e2 > dy) { err += dy; x0 += sx; } // step x (strict: exact ties stay on the major axis)
    if (e2 < dx) { err += dx; y0 += sy; } // step y
  }
}

export function line(x0: number, y0: number, x1: number, y1: number): Point[] {
  return [...iterLine(x0, y0, x1, y1)];
}

/** First blocking cell strictly between the endpoints, or null when the view is clear. */
export function firstBlocker(x0: number, y0: number, x1: number, y1: number, isBlocked: IsBlocked): Point | null {
  for (const [x, y] of iterLine(x0, y0, x1, y1)) {
    if ((x === x0 && y === y0) || (x === x1 && y === y1)) continue;
    if (isBlocked(x, y)) return [x, y];
  }
  return null;
}

export function hasLineOfSight(x0: number, y0: number, x1: number, y1: number, isBlocked: IsBlocked): boolean {
  return firstBlocker(x0, y0, x1, y1, isBlocked) === null;
}
