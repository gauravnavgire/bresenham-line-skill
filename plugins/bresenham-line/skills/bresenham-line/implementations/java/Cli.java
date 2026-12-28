import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.util.HashSet;
import java.util.Set;
import java.util.StringJoiner;

/** Test driver for tests/vectors.json (see tools/check_all.py). Reads commands on stdin. */
public final class Cli {
    public static void main(String[] args) throws Exception {
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        for (String raw; (raw = in.readLine()) != null; ) {
            String[] t = raw.trim().split("\\s+");
            if (t[0].isEmpty()) continue;
            int[] a = new int[t.length - 1];
            for (int i = 1; i < t.length; i++) a[i - 1] = Integer.parseInt(t[i]);
            if (t[0].equals("line")) {
                StringJoiner j = new StringJoiner(" ");
                for (Bresenham.Point p : Bresenham.line(a[0], a[1], a[2], a[3])) j.add(p.x() + "," + p.y());
                System.out.println(j);
            } else if (t[0].equals("los")) {
                Set<Long> walls = new HashSet<>();
                for (int i = 0; i < a[4]; i++) walls.add(key(a[5 + 2 * i], a[6 + 2 * i]));
                Bresenham.Point hit = Bresenham.firstBlocker(a[0], a[1], a[2], a[3], (x, y) -> walls.contains(key(x, y)));
                System.out.println(hit == null ? "visible" : "blocked " + hit.x() + "," + hit.y());
            }
        }
    }

    private static long key(int x, int y) { return ((long) x << 32) ^ (y & 0xffffffffL); }
}
