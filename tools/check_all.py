"""Build and run every reference implementation against the shared test vectors.

Usage: python3 tools/check_all.py [language ...]

Each implementation ships a small cli that reads commands on stdin:
  line x0 y0 x1 y1                 -> "x,y x,y ..."
  los x0 y0 x1 y1 n wx1 wy1 ...    -> "visible" or "blocked x,y"
Besides tests/vectors.json, every line is also checked against an independent
definition (exact rational rounding, ties toward the start) on random segments.
Builds go to a temporary directory; languages whose toolchain is missing are skipped.
"""
import json, math, os, random, shutil, subprocess, sys, tempfile
from fractions import Fraction

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "plugins", "bresenham-line", "skills", "bresenham-line")
IMPL = os.path.join(SKILL, "implementations")
GODOT = os.environ.get("GODOT") or shutil.which("godot") or shutil.which("godot4")


def spec_line(x0, y0, x1, y1):
    """Cell i on the major axis; minor offset = |d|*i/n rounded, exact .5 toward the start."""
    n = max(abs(x1 - x0), abs(y1 - y0))
    if n == 0:
        return [(x0, y0)]

    def off(d, i):
        v = Fraction(abs(d) * i, n)
        r = math.ceil(v - Fraction(1, 2))  # round half down
        return r if d >= 0 else -r

    return [(x0 + off(x1 - x0, i), y0 + off(y1 - y0, i)) for i in range(n + 1)]


def need(*tools):
    return all(shutil.which(t) for t in tools)


def languages(build):
    d = lambda *p: os.path.join(IMPL, *p)
    return {
        "python": (need("python3"), [], ["python3", "-I", d("python", "cli.py")]),
        "javascript": (need("node"), [], ["node", d("javascript", "cli.js")]),
        "typescript": (need("tsc", "node"),
                       [["tsc", "-p", d("typescript", "tsconfig.json"), "--outDir", os.path.join(build, "ts")],
                        ["sh", "-c", f'echo \'{{"type":"module"}}\' > "{os.path.join(build, "ts", "package.json")}"']],
                       ["node", os.path.join(build, "ts", "cli.js")]),
        "java": (need("javac", "java"),
                 [["javac", "-d", os.path.join(build, "java"), d("java", "Bresenham.java"), d("java", "Cli.java")]],
                 ["java", "-cp", os.path.join(build, "java"), "Cli"]),
        "csharp": (need("dotnet"),
                   [["dotnet", "build", d("csharp", "Bresenham.csproj"), "-nologo", "-v", "q", "-o", os.path.join(build, "cs"),
                     f"-p:BaseIntermediateOutputPath={os.path.join(build, 'cs-obj')}/"]],
                   ["dotnet", os.path.join(build, "cs", "Bresenham.dll")]),
        "cpp": (need("g++"),
                [["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror", d("cpp", "cli.cpp"), "-o", os.path.join(build, "cpp-cli")]],
                [os.path.join(build, "cpp-cli")]),
        "rust": (need("cargo"),
                 [["cargo", "test", "-q", "--manifest-path", d("rust", "Cargo.toml"), "--target-dir", os.path.join(build, "rust")],
                  ["cargo", "build", "-q", "--release", "--manifest-path", d("rust", "Cargo.toml"), "--target-dir", os.path.join(build, "rust")]],
                 [os.path.join(build, "rust", "release", "cli")]),
        "go": (need("go"),
               [["sh", "-c", f'cd "{d("go")}" && go vet ./... && go build -o "{os.path.join(build, "go-cli")}" ./cmd/cli']],
               [os.path.join(build, "go-cli")]),
        # Godot 4 reads the commands from a file and prefixes each result with "> ";
        # it also runs the supercover cases. Set GODOT to the binary if it isn't on PATH.
        "gdscript": (bool(GODOT), [],
                     [GODOT or "godot", "--headless", "--path", d("gdscript"), "--script", d("gdscript", "cli.gd"),
                      "--", os.path.join(build, "commands.txt")]),
    }


def main():
    vectors = json.load(open(os.path.join(SKILL, "tests", "vectors.json")))
    rng = random.Random(1965)  # Bresenham published in 1965
    randoms = [tuple(rng.randint(-60, 60) for _ in range(4)) for _ in range(400)]

    cmds, expect = [], []
    for c in vectors["lines"]:
        cmds.append("line %d %d %d %d" % (*c["from"], *c["to"]))
        expect.append(" ".join(f"{x},{y}" for x, y in c["points"]))
    for c in vectors["line_of_sight"]:
        flat = " ".join(f"{x} {y}" for x, y in c["walls"])
        cmds.append(f"los {c['from'][0]} {c['from'][1]} {c['to'][0]} {c['to'][1]} {len(c['walls'])} {flat}".strip())
        expect.append("visible" if c["visible"] else "blocked %d,%d" % tuple(c["first_blocker"]))
    for a in randoms:
        cmds.append("line %d %d %d %d" % a)
        expect.append(" ".join(f"{x},{y}" for x, y in spec_line(*a)))
    stdin = "\n".join(cmds) + "\n"
    cover_cmds = ["cover %d %d %d %d" % (*c["from"], *c["to"]) for c in vectors["supercover"]]
    cover_expect = [" ".join(f"{x},{y}" for x, y in c["points"]) for c in vectors["supercover"]]

    only = set(sys.argv[1:])
    failed, skipped = [], []
    if not only or "python" in only:
        sys.path.insert(0, os.path.join(IMPL, "python"))
        from bresenham import supercover
        sc_bad = [c["name"] for c in vectors["supercover"]
                  if [list(p) for p in supercover(*c["from"], *c["to"])] != c["points"]]
        if sc_bad:
            failed.append("python supercover")
            print("FAIL python supercover:", ", ".join(sc_bad))
        else:
            print(f"PASS python supercover: {len(vectors['supercover'])} cases")
    with tempfile.TemporaryDirectory() as build:
        for name, (available, steps, run) in languages(build).items():
            if only and name not in only:
                continue
            if not available:
                skipped.append(name)
                print(f"SKIP {name}: toolchain not found")
                continue
            file_input = name == "gdscript"
            these_cmds = cmds + cover_cmds if file_input else cmds
            these_expect = expect + cover_expect if file_input else expect
            try:
                for step in steps:
                    subprocess.run(step, check=True, capture_output=True, text=True)
                if file_input:
                    with open(os.path.join(build, "commands.txt"), "w") as f:
                        f.write("\n".join(these_cmds) + "\n")
                res = subprocess.run(run, input=None if file_input else stdin,
                                     capture_output=True, text=True, check=True, timeout=300)
            except subprocess.CalledProcessError as e:
                failed.append(name)
                print(f"FAIL {name}: {' '.join(e.cmd)}\n{(e.stdout or '')[-2000:]}{(e.stderr or '')[-2000:]}")
                continue
            got = res.stdout.split("\n")
            if file_input:  # drop the engine banner, keep only "> " result lines
                got = [g[2:] for g in got if g.startswith("> ")]
            bad = [i for i, want in enumerate(these_expect) if i >= len(got) or got[i].strip() != want]
            if bad:
                failed.append(name)
                for i in bad[:3]:
                    print(f"FAIL {name}: {these_cmds[i]}\n  want {these_expect[i]}\n  got  {got[i] if i < len(got) else '<nothing>'}")
            else:
                print(f"PASS {name}: {len(these_expect)} cases")
    print(f"\n{len(failed)} failed, {len(skipped)} skipped")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
