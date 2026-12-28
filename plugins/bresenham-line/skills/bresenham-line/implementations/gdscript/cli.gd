## Test driver for tests/vectors.json (see tools/check_all.py).
## Run: godot --headless --script cli.gd -- <commands-file>
## Reads one command per line and prints each result prefixed with "> "
## (Godot prints its own banner first, which the harness ignores):
##   line x0 y0 x1 y1               -> "> x,y x,y ..."
##   los x0 y0 x1 y1 n wx1 wy1 ...  -> "> visible" or "> blocked x,y"
##   cover x0 y0 x1 y1              -> "> x,y x,y ..."   (supercover)
extends SceneTree

const B = preload("bresenham.gd")


func _fmt(cells: Array) -> String:
	var parts := PackedStringArray()
	for c in cells:
		parts.append("%d,%d" % [c.x, c.y])
	return " ".join(parts)


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var f := FileAccess.open(args[0], FileAccess.READ)
	while not f.eof_reached():
		var t := f.get_line().strip_edges().split(" ", false)
		if t.is_empty():
			continue
		var a: Array[int] = []
		for i in range(1, t.size()):
			a.append(t[i].to_int())
		var p0 := Vector2i(a[0], a[1])
		var p1 := Vector2i(a[2], a[3])
		if t[0] == "line":
			print("> " + _fmt(B.line(p0, p1)))
		elif t[0] == "cover":
			print("> " + _fmt(B.supercover(p0, p1)))
		elif t[0] == "los":
			var walls := {}
			for i in a[4]:
				walls[Vector2i(a[5 + 2 * i], a[6 + 2 * i])] = true
			var hit = B.first_blocker(p0, p1, func(c: Vector2i) -> bool: return walls.has(c))
			print("> visible" if hit == null else "> blocked %d,%d" % [hit.x, hit.y])
	quit()
