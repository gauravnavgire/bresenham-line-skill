// Package bresenham implements Bresenham's line algorithm: integer-only grid
// lines for all octants. Reference implementation for the bresenham-line skill.
//
//	bresenham.Line(0, 0, 8, 3) // (0,0) (1,0) (2,1) (3,1) (4,1) (5,2) (6,2) (7,3) (8,3)
package bresenham

// Point is one grid cell.
type Point struct{ X, Y int }

// Walk calls visit for every cell from (x0, y0) to (x1, y1), both endpoints
// included. Returning false from visit stops the walk early.
func Walk(x0, y0, x1, y1 int, visit func(x, y int) bool) {
	dx, sx := abs64(int64(x1)-int64(x0)), 1
	if x0 >= x1 {
		sx = -1
	}
	dy, sy := -abs64(int64(y1)-int64(y0)), 1
	if y0 >= y1 {
		sy = -1
	}
	err := dx + dy
	x, y := x0, y0
	for {
		if !visit(x, y) {
			return
		}
		if x == x1 && y == y1 {
			return
		}
		e2 := 2 * err
		if e2 > dy { // step x (strict: exact ties stay on the major axis)
			err += dy
			x += sx
		}
		if e2 < dx { // step y
			err += dx
			y += sy
		}
	}
}

// Line returns every cell of the line as a slice.
func Line(x0, y0, x1, y1 int) []Point {
	var out []Point
	Walk(x0, y0, x1, y1, func(x, y int) bool { out = append(out, Point{x, y}); return true })
	return out
}

// FirstBlocker returns the first blocking cell strictly between the endpoints.
// ok is false when the view is clear.
func FirstBlocker(x0, y0, x1, y1 int, isBlocked func(x, y int) bool) (hit Point, ok bool) {
	Walk(x0, y0, x1, y1, func(x, y int) bool {
		if (x == x0 && y == y0) || (x == x1 && y == y1) {
			return true
		}
		if isBlocked(x, y) {
			hit, ok = Point{x, y}, true
			return false
		}
		return true
	})
	return hit, ok
}

// HasLineOfSight reports whether no cell strictly between the endpoints blocks.
func HasLineOfSight(x0, y0, x1, y1 int, isBlocked func(x, y int) bool) bool {
	_, blocked := FirstBlocker(x0, y0, x1, y1, isBlocked)
	return !blocked
}

func abs64(v int64) int64 {
	if v < 0 {
		return -v
	}
	return v
}
