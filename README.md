# Bresenham line skill

A skill for coding agents (Claude Code and any agent that reads `SKILL.md` files) that
implements **Bresenham's line algorithm** correctly in whatever language you ask for.

Ask your agent things like:

- "Add Bresenham line of sight to my Godot tile map." (or Unity, Rust, anything else)
- "Draw a line between two tiles in my pixel editor, TypeScript please."
- "Check whether the guard at (1,7) can see the player at (8,2)."

The agent gets one exact definition of the line, reference code in **Python, JavaScript, TypeScript, Java, C#, C++, Rust, Go and GDScript
(Godot 4)**, and a set of expected outputs, so the code it
writes is integer-only, handles all eight octants, includes both endpoints and passes the
same tests everywhere.

```text
(0,0) → (8,3):  (0,0) (1,0) (2,1) (3,1) (4,1) (5,2) (6,2) (7,3) (8,3)
```

## What's inside

```text
.claude-plugin/marketplace.json        Claude Code marketplace listing
plugins/bresenham-line/
  .claude-plugin/plugin.json           plugin manifest
  skills/bresenham-line/
    SKILL.md                           the skill: contract, algorithm, workflow, tests
    references/variants.md             line of sight, first hit, supercover, symmetry, FOV
    references/testing.md              how to load the vectors, property checks
    references/porting.md              notes per language family (Godot, C, Kotlin, shaders...)
    implementations/<language>/        reference code, one folder per language
    tests/vectors.json                 22 lines, 9 line of sight and 5 supercover cases
tools/check_all.py                     builds and tests every implementation
tools/make_vectors.py                  regenerates tests/vectors.json
```

## Install

### Claude Code (plugin marketplace)

In Claude Code 2.1.275 or later, one command adds the marketplace and installs the plugin:

```text
/plugin install bresenham-line --marketplace gauravnavgire/bresenham-line-skill
```

On any version with plugin support, use two steps:

```text
/plugin marketplace add gauravnavgire/bresenham-line-skill
/plugin install bresenham-line@bresenham-line-skill
```

Then ask for a Bresenham line in any project. The skill loads by itself when the task
fits, or you can name it: "use the bresenham-line skill".

### Claude Code (skill only, no plugin)

```bash
git clone https://github.com/gauravnavgire/bresenham-line-skill.git
cp -r bresenham-line-skill/plugins/bresenham-line/skills/bresenham-line ~/.claude/skills/
```

Use `.claude/skills/` inside a project instead of `~/.claude/skills/` to share it with
your team through the repo.

### Other coding agents

- **Agents that support Agent Skills (`SKILL.md`):** copy the
  `plugins/bresenham-line/skills/bresenham-line` folder into your agent's skills folder.
  Your agent's docs say where that is.
- **Agents without skill support:** copy the contents of
  [`SKILL.md`](plugins/bresenham-line/skills/bresenham-line/SKILL.md) into your agent's
  instructions file (for example `AGENTS.md` or your editor's rules file), or attach it
  to the chat. Copy `tests/vectors.json` too if you want the agent to write tests from it.
- **Claude apps:** zip the `bresenham-line` skill folder and upload it where your Claude
  app lets you add skills.

## The rules the skill enforces

- Integer arithmetic only, no floats or rounding calls.
- All eight octants, any endpoint order, negative coordinates.
- Both endpoints included; exactly `max(|dx|, |dy|) + 1` cells, 8-connected.
- Exact ties stay on the cell closer to the start (the textbook `D > 0` rule), so
  results match the vectors in every language.
- Line of sight skips the viewer's and the target's own cells.

## Tested

Every reference implementation was built and run against the same 31 vector cases plus
400 random segments checked against an independent exact-rational definition (GDScript
also runs the 5 supercover cases):

```text
$ python3 tools/check_all.py
PASS python supercover: 5 cases
PASS python: 431 cases
PASS javascript: 431 cases
PASS typescript: 431 cases
PASS java: 431 cases
PASS csharp: 431 cases
PASS cpp: 431 cases
PASS rust: 431 cases
PASS go: 431 cases
PASS gdscript: 436 cases
```

GDScript was run in Godot 4.8 (headless). For GDScript the harness needs a Godot 4
binary on `PATH` as `godot` or `godot4`, or set `GODOT=/path/to/godot`. Godot may print a
harmless "Could not load global script cache" line, because the test project has never
been opened in the editor.

Godot 4.4 and later also have the built-in `Geometry2D.bresenham_line()`. In Godot 4.8 it
returned exactly the same cells as `bresenham.gd` on all 30,625 segments tried, so the two
can be mixed. The script adds early exit, line of sight, supercover and Godot 4.0 to 4.3.

To run it yourself you need the toolchains you want to test (`python3`, `node`, `tsc`,
`javac`, `dotnet` 8, `g++`, `cargo`, `go`, `godot` 4); missing ones are skipped. Pass language names
to test only some: `python3 tools/check_all.py rust go`.

## Contributing

Ports to more languages are welcome. Add `implementations/<language>/` with the library
file and a `cli` driver that speaks the stdin protocol described at the top of
`tools/check_all.py`, register it in that script, and make sure it passes.

## License

[MIT](LICENSE)
