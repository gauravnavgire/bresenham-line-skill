// Bresenham's line algorithm: integer-only grid lines for all octants.
// Reference implementation for the bresenham-line skill (C# 10+, no dependencies).
//
//   Bresenham.Line(0, 0, 8, 3) -> (0,0) (1,0) (2,1) (3,1) (4,1) (5,2) (6,2) (7,3) (8,3)
using System;
using System.Collections.Generic;

public readonly record struct GridPoint(int X, int Y);

public static class Bresenham
{
    /// <summary>Every cell from (x0, y0) to (x1, y1), both endpoints included.</summary>
    public static IEnumerable<GridPoint> Line(int x0, int y0, int x1, int y1)
    {
        // long arithmetic so the widest int spans cannot overflow
        long dx = Math.Abs((long)x1 - x0);
        int sx = x0 < x1 ? 1 : -1;
        long dy = -Math.Abs((long)y1 - y0);
        int sy = y0 < y1 ? 1 : -1;
        long err = dx + dy;
        int x = x0, y = y0;
        while (true)
        {
            yield return new GridPoint(x, y);
            if (x == x1 && y == y1) yield break;
            long e2 = 2 * err;
            if (e2 > dy) { err += dy; x += sx; } // step x (strict: exact ties stay on the major axis)
            if (e2 < dx) { err += dx; y += sy; } // step y
        }
    }

    /// <summary>First blocking cell strictly between the endpoints, or null when the view is clear.</summary>
    public static GridPoint? FirstBlocker(int x0, int y0, int x1, int y1, Func<int, int, bool> isBlocked)
    {
        foreach (var p in Line(x0, y0, x1, y1))
        {
            if ((p.X == x0 && p.Y == y0) || (p.X == x1 && p.Y == y1)) continue;
            if (isBlocked(p.X, p.Y)) return p;
        }
        return null;
    }

    public static bool HasLineOfSight(int x0, int y0, int x1, int y1, Func<int, int, bool> isBlocked) =>
        FirstBlocker(x0, y0, x1, y1, isBlocked) is null;
}
