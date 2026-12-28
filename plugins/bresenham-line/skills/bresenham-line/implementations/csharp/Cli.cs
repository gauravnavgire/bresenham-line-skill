// Test driver for tests/vectors.json (see tools/check_all.py). Reads commands on stdin.
using System;
using System.Collections.Generic;
using System.Linq;

public static class Cli
{
    public static void Main()
    {
        string? raw;
        while ((raw = Console.ReadLine()) != null)
        {
            var t = raw.Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries);
            if (t.Length == 0) continue;
            var a = t.Skip(1).Select(int.Parse).ToArray();
            if (t[0] == "line")
            {
                Console.WriteLine(string.Join(" ", Bresenham.Line(a[0], a[1], a[2], a[3]).Select(p => $"{p.X},{p.Y}")));
            }
            else if (t[0] == "los")
            {
                var walls = new HashSet<(int, int)>();
                for (int i = 0; i < a[4]; i++) walls.Add((a[5 + 2 * i], a[6 + 2 * i]));
                var hit = Bresenham.FirstBlocker(a[0], a[1], a[2], a[3], (x, y) => walls.Contains((x, y)));
                Console.WriteLine(hit is GridPoint h ? $"blocked {h.X},{h.Y}" : "visible");
            }
        }
    }
}
