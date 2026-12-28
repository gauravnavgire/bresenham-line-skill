## Bresenham's line algorithm: integer-only grid lines for all octants.
## Reference implementation for the bresenham-line skill (Godot 4, GDScript 2.0, no dependencies).
##
##     Bresenham.line(Vector2i(0, 0), Vector2i(8, 3))
##     # [(0, 0), (1, 0), (2, 1), (3, 1), (4, 1), (5, 2), (6, 2), (7, 3), (8, 3)]
##
## Line of sight on a TileMapLayer, treating any painted tile on the "walls" layer as solid:
##
##     var walls: TileMapLayer = $Walls
##     var guard_cell := walls.local_to_map(guard.position)
##     var player_cell := walls.local_to_map(player.position)
##     var sees := Bresenham.has_line_of_sight(guard_cell, player_cell,
##             func(c: Vector2i) -> bool: return walls.get_cell_source_id(c) != -1)
##
## Godot 4.4+ also has Geometry2D.bresenham_line(from, to). It uses the same tie rule as this
## file, so the two return the same cells; use this script when you need early exit (walk),
## line of sight, supercover or Godot versions before 4.4.
class_name Bresenham
extends RefCounted


## Calls visit(cell) for every cell from `from` to `to`, both endpoints included.
## visit must return true to continue or false to stop early. Allocates nothing.
static func walk(from: Vector2i, to: Vector2i, visit: Callable) -> void:
	# GDScript ints are 64-bit, so the error term cannot overflow for Vector2i input.
	var dx: int = absi(to.x - from.x)
	var sx: int = 1 if from.x < to.x else -1
	var dy: int = -absi(to.y - from.y)
	var sy: int = 1 if from.y < to.y else -1
	var err: int = dx + dy
	var x: int = from.x
	var y: int = from.y
	while true:
		if not visit.call(Vector2i(x, y)):
			return
		if x == to.x and y == to.y:
			return
		var e2: int = 2 * err
		if e2 > dy:  # step x (strict: exact ties stay on the major axis)
			err += dy
			x += sx
		if e2 < dx:  # step y
			err += dx
			y += sy


## Every cell from `from` to `to`, both endpoints included.
static func line(from: Vector2i, to: Vector2i) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	var dx: int = absi(to.x - from.x)
	var sx: int = 1 if from.x < to.x else -1
	var dy: int = -absi(to.y - from.y)
	var sy: int = 1 if from.y < to.y else -1
	var err: int = dx + dy
	var x: int = from.x
	var y: int = from.y
	while true:
		out.append(Vector2i(x, y))
		if x == to.x and y == to.y:
			return out
		var e2: int = 2 * err
		if e2 > dy:  # step x (strict: exact ties stay on the major axis)
			err += dy
			x += sx
		if e2 < dx:  # step y
			err += dx
			y += sy
	return out


## First blocking cell strictly between the endpoints, or null when the view is clear.
## The start (viewer) and end (target) cells are never tested.
## is_blocked takes a Vector2i and returns bool.
static func first_blocker(from: Vector2i, to: Vector2i, is_blocked: Callable) -> Variant:
	for c in line(from, to):
		if c == from or c == to:
			continue
		if is_blocked.call(c):
			return c
	return null


## True when no cell strictly between the endpoints blocks the line.
static func has_line_of_sight(from: Vector2i, to: Vector2i, is_blocked: Callable) -> bool:
	return typeof(first_blocker(from, to, is_blocked)) == TYPE_NIL


## Every cell the segment between the two cell centres touches. Where it passes exactly
## through a grid corner, both side cells are included, so walls never leak at diagonals.
static func supercover(from: Vector2i, to: Vector2i) -> Array[Vector2i]:
	var nx: int = absi(to.x - from.x)
	var ny: int = absi(to.y - from.y)
	var sx: int = 1 if to.x > from.x else -1
	var sy: int = 1 if to.y > from.y else -1
	var x: int = from.x
	var y: int = from.y
	var out: Array[Vector2i] = [Vector2i(x, y)]
	var ix: int = 0
	var iy: int = 0
	while ix < nx or iy < ny:
		var decision: int = (1 + 2 * ix) * ny - (1 + 2 * iy) * nx
		if decision == 0:  # passes exactly through a corner
			out.append(Vector2i(x + sx, y))
			out.append(Vector2i(x, y + sy))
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
		out.append(Vector2i(x, y))
	return out
