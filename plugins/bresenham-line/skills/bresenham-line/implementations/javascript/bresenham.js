// Bresenham's line algorithm: integer-only grid lines for all octants.
// Reference implementation for the bresenham-line skill (ES module, no dependencies).
//
//   line(0, 0, 8, 3)
//   // [[0,0],[1,0],[2,1],[3,1],[4,1],[5,2],[6,2],[7,3],[8,3]]

/**
 * Yield every grid cell from (x0, y0) to (x1, y1), both endpoints included.
 * Arguments must be integers (safe integers in JS).
 * @returns {Generator<[number, number]>}
 */
export function* iterLine(x0, y0, x1, y1) {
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

/** @returns {Array<[number, number]>} */
export function line(x0, y0, x1, y1) {
  return [...iterLine(x0, y0, x1, y1)];
}

/**
 * First blocking cell strictly between the endpoints, or null if the view is clear.
 * The start (viewer) and end (target) cells are never tested.
 * @param {(x: number, y: number) => boolean} isBlocked
 * @returns {[number, number] | null}
 */
export function firstBlocker(x0, y0, x1, y1, isBlocked) {
  for (const [x, y] of iterLine(x0, y0, x1, y1)) {
    if ((x === x0 && y === y0) || (x === x1 && y === y1)) continue;
    if (isBlocked(x, y)) return [x, y];
  }
  return null;
}

export function hasLineOfSight(x0, y0, x1, y1, isBlocked) {
  return firstBlocker(x0, y0, x1, y1, isBlocked) === null;
}
