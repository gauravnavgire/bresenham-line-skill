# Porting notes by language family

The canonical loop is the same everywhere. These notes cover the places where ports
usually go wrong.

## Reference files

| Language | Files | Shape |
|---|---|---|
| Python 3.8+ | `implementations/python/bresenham.py` | generator `iter_line`, `line`, `first_blocker`, `has_line_of_sight`, `supercover` |
| JavaScript (ES2015+, ESM) | `implementations/javascript/bresenham.js` | generator `iterLine`, `line`, `firstBlocker`, `hasLineOfSight` |
| TypeScript | `implementations/typescript/bresenham.ts` | same, with `Point` and `IsBlocked` types |
| Java 16+ | `implementations/java/Bresenham.java` | `forEach` visitor, `line` list, `firstBlocker`, `record Point` |
| C# 10+ | `implementations/csharp/Bresenham.cs` | `IEnumerable<GridPoint>` with `yield return` |
| C++17 | `implementations/cpp/bresenham.hpp` | header-only, `for_each` visitor with early stop, `std::optional` hit |
| Rust 2021 | `implementations/rust/src/lib.rs` | `Line` iterator struct, `first_blocker` with `FnMut` |
| Go 1.21+ | `implementations/go/bresenham.go` | `Walk` visitor with early stop, `Line` slice, `FirstBlocker` |
| GDScript (Godot 4) | `implementations/gdscript/bresenham.gd` | `class_name Bresenham`: `walk` with a `Callable`, `line`, `first_blocker`, `has_line_of_sight`, `supercover`, all on `Vector2i` |

Each folder also has a `cli` file that is only a test driver for the repository's
harness (plus `project.godot` for GDScript). Do not copy those into the user's project.

## C and other C-family languages

Port the C++ visitor with a function pointer and a `void *ctx`, or fill a caller-owned
buffer sized `max(|dx|, |dy|) + 1`. Use `int64_t` for `err`, `dx`, `dy` if coordinates
can exceed about 2^30. Use `llabs`, not `abs`, on 64-bit values.

## Kotlin, Swift, Scala, Dart

Use the language's sequence builder (`sequence { yield(...) }` in Kotlin,
`AnyIterator`/`Sequence` in Swift, `Iterator` in Scala, `sync*` generators in Dart).
Swift traps on overflow by default, so use `Int64` for the error term if coordinates can be large (`Int` is 32-bit on some watchOS devices).

## GDScript (Godot 4)

Copy `implementations/gdscript/bresenham.gd` into the project (for example
`res://scripts/bresenham.gd`); `class_name Bresenham` makes it global. Keep every
variable typed `int` and use `absi`, never `abs` or `/`, so nothing turns into a float.
Pass cells as `Vector2i` and the blocking test as a `Callable` that takes a `Vector2i`,
such as `func(c): return walls.get_cell_source_id(c) != -1` for a `TileMapLayer`
(`get_cell_source_id(0, c)` on the older `TileMap`). Convert positions with
`local_to_map` first. GDScript `int` is 64-bit, so the error term cannot overflow.

Godot 4.4 and later expose `Geometry2D.bresenham_line(from, to)`. The engine source uses
the same tie rule as this skill (the minor step waits until `err < 0`), and a
translation of it matched the reference on every segment tried. It returns an array
only; use the script for early exit, line of sight or supercover. Godot 3 has neither
`Vector2i` nor typed arrays: port the Python reference with `Vector2` holding whole
numbers and plain `Array`s.

## Lua, Ruby, PHP

Dynamic integers are fine. Make sure division is never used: Lua's `/` returns a float,
which turns an integer port into a float one. A callback or returned array is the
idiomatic shape.

## Unity (C#) and Unreal (C++)

Use the C# or C++ reference as is, with `Vector2Int` or `FIntPoint` as the point type.
Avoid allocating a list per call in hot paths; prefer the visitor or iterator form.

## Shaders (HLSL, GLSL, WGSL)

Loops need a fixed upper bound. Compute `n = max(abs(dx), abs(dy))` and loop
`for (int i = 0; i <= MAX_STEPS; ++i) { if (i > n) break; ... }`. Integer math is
available in all modern shader models; do not fall back to floats.

## Fixed-point and embedded

The algorithm needs only add, subtract, compare and a doubling (shift left by 1). It
runs on 8-bit and 16-bit targets; size `err` to hold `2 * (dx + |dy|)`.

## Functional languages (Haskell, Elixir, Clojure, F#)

Write it as an unfold over the state `(x, y, err)` that stops after emitting the end
cell. Keep the two conditional steps independent; both use the same `e2`.
