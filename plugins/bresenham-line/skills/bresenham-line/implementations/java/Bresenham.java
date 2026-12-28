import java.util.ArrayList;
import java.util.List;

/**
 * Bresenham's line algorithm: integer-only grid lines for all octants.
 * Reference implementation for the bresenham-line skill (Java 16+, no dependencies).
 *
 * <pre>Bresenham.line(0, 0, 8, 3) -> (0,0) (1,0) (2,1) (3,1) (4,1) (5,2) (6,2) (7,3) (8,3)</pre>
 */
public final class Bresenham {
    private Bresenham() {}

    public record Point(int x, int y) {}

    @FunctionalInterface
    public interface CellVisitor { void visit(int x, int y); }

    @FunctionalInterface
    public interface BlockTest { boolean isBlocked(int x, int y); }

    /** Visit every cell from (x0, y0) to (x1, y1), both endpoints included, without allocating. */
    public static void forEach(int x0, int y0, int x1, int y1, CellVisitor visitor) {
        // long arithmetic so even Integer.MIN_VALUE..MAX_VALUE spans cannot overflow
        long dx = Math.abs((long) x1 - x0);
        int sx = x0 < x1 ? 1 : -1;
        long dy = -Math.abs((long) y1 - y0);
        int sy = y0 < y1 ? 1 : -1;
        long err = dx + dy;
        int x = x0, y = y0;
        while (true) {
            visitor.visit(x, y);
            if (x == x1 && y == y1) return;
            long e2 = 2 * err;
            if (e2 > dy) { err += dy; x += sx; } // step x (strict: exact ties stay on the major axis)
            if (e2 < dx) { err += dx; y += sy; } // step y
        }
    }

    public static List<Point> line(int x0, int y0, int x1, int y1) {
        List<Point> out = new ArrayList<>();
        forEach(x0, y0, x1, y1, (x, y) -> out.add(new Point(x, y)));
        return out;
    }

    /** First blocking cell strictly between the endpoints, or null when the view is clear. */
    public static Point firstBlocker(int x0, int y0, int x1, int y1, BlockTest test) {
        for (Point p : line(x0, y0, x1, y1)) {
            if ((p.x() == x0 && p.y() == y0) || (p.x() == x1 && p.y() == y1)) continue;
            if (test.isBlocked(p.x(), p.y())) return p;
        }
        return null;
    }

    public static boolean hasLineOfSight(int x0, int y0, int x1, int y1, BlockTest test) {
        return firstBlocker(x0, y0, x1, y1, test) == null;
    }
}
