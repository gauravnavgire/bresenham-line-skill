# bresenham-line plugin

This Claude Code plugin adds one skill, `bresenham-line`, that teaches a coding agent to
implement Bresenham's line algorithm correctly in any programming language. It covers
integer-only lines in all eight octants with both endpoints included, tile-map line of
sight, first-hit raycasts and supercover lines. It ships tested reference code in Python,
JavaScript, TypeScript, Java, C#, C++, Rust, Go and GDScript (Godot 4), and a shared set of expected outputs
the agent turns into unit tests in your project.

Install it in Claude Code with:

```text
/plugin install bresenham-line --marketplace gauravnavgire/bresenham-line-skill
```

No setup is needed after install. Ask for a Bresenham line, a grid line, or line of sight
on a tile map, and the skill loads when the task fits. See the repository README for
install steps and other agents.
