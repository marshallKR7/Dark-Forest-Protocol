import java.nio.file.*;
import java.util.*;

/**
 * Large test inputs cannot be Java literals: javac caps a method's bytecode at
 * 64KB and a 200k-element array initialiser blows straight past it ("code too
 * large"). Stress cases are what enforce intended complexity, so those arrays
 * spill to a flat side file and get read back here.
 *
 * This is still not JSON parsing — the formats are deliberately trivial, which
 * keeps the "Java never parses structured data" property of the judge intact.
 */
public final class Bulk {
    private static String read(String name) {
        try {
            return Files.readString(Paths.get(name));
        } catch (Exception e) {
            throw new RuntimeException("cannot read bulk input " + name, e);
        }
    }

    private static String[] split(String s) {
        s = s.strip();
        return s.isEmpty() ? new String[0] : s.split(",");
    }

    /** One line, comma-separated. */
    public static int[] ints(String name) {
        String[] parts = split(read(name));
        int[] out = new int[parts.length];
        for (int i = 0; i < parts.length; i++) out[i] = Integer.parseInt(parts[i].strip());
        return out;
    }

    public static long[] longs(String name) {
        String[] parts = split(read(name));
        long[] out = new long[parts.length];
        for (int i = 0; i < parts.length; i++) out[i] = Long.parseLong(parts[i].strip());
        return out;
    }

    public static double[] doubles(String name) {
        String[] parts = split(read(name));
        double[] out = new double[parts.length];
        for (int i = 0; i < parts.length; i++) out[i] = Double.parseDouble(parts[i].strip());
        return out;
    }

    /** One row per line, comma-separated within a row. */
    public static int[][] intGrid(String name) {
        String body = read(name).strip();
        if (body.isEmpty()) return new int[0][];
        String[] lines = body.split("\n");
        int[][] out = new int[lines.length][];
        for (int r = 0; r < lines.length; r++) {
            String[] parts = split(lines[r]);
            out[r] = new int[parts.length];
            for (int c = 0; c < parts.length; c++) out[r][c] = Integer.parseInt(parts[c].strip());
        }
        return out;
    }

    /** One value per line; \n and \\ are escaped so values may contain newlines. */
    public static String[] strings(String name) {
        String body = read(name);
        if (body.isEmpty()) return new String[0];
        if (body.endsWith("\n")) body = body.substring(0, body.length() - 1);
        String[] lines = body.split("\n", -1);
        String[] out = new String[lines.length];
        for (int i = 0; i < lines.length; i++) out[i] = unescape(lines[i]);
        return out;
    }

    public static char[][] charGrid(String name) {
        String[] rows = strings(name);
        char[][] out = new char[rows.length][];
        for (int i = 0; i < rows.length; i++) out[i] = rows[i].toCharArray();
        return out;
    }

    /** The entire file as one String — for inputs past javac's 64KB literal cap. */
    public static String text(String name) {
        return read(name);
    }

    public static List<Integer> intList(String name) {
        List<Integer> out = new ArrayList<>();
        for (int v : ints(name)) out.add(v);
        return out;
    }

    public static List<String> stringList(String name) {
        return new ArrayList<>(Arrays.asList(strings(name)));
    }

    public static ListNode list(String name) {
        return ListNode.build(ints(name));
    }

    private static String unescape(String s) {
        StringBuilder sb = new StringBuilder(s.length());
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '\\' && i + 1 < s.length()) {
                char n = s.charAt(++i);
                sb.append(n == 'n' ? '\n' : n == 'r' ? '\r' : n == 't' ? '\t' : n);
            } else {
                sb.append(c);
            }
        }
        return sb.toString();
    }

    private Bulk() {}
}
