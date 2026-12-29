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

    /** One escaped line holding every char — Task Scheduler's tasks, say. */
    public static char[] chars(String name) {
        String body = read(name);
        if (body.endsWith("\n")) body = body.substring(0, body.length() - 1);
        return unescape(body).toCharArray();
    }

    /** The entire file as one String — for inputs past javac's 64KB literal cap. */
    public static String text(String name) {
        return read(name);
    }

    /**
     * A design-problem op sequence: one op per line, tab-separated, first token
     * the op name, every argument tagged with its type —
     *   iN int/long · dN double · sTEXT string (\t \n \\ escaped) · b1/b0 boolean
     *   n null · a1,2,3 int[]
     * Each returned row is {opName, arg0, arg1, ...}.
     */
    public static List<Object[]> ops(String name) {
        String body = read(name);
        List<Object[]> out = new ArrayList<>();
        for (String line : body.split("\n", -1)) {
            if (line.isEmpty()) continue;
            String[] tok = line.split("\t", -1);
            Object[] row = new Object[tok.length];
            row[0] = tok[0];
            for (int i = 1; i < tok.length; i++) row[i] = arg(tok[i]);
            out.add(row);
        }
        return out;
    }

    private static Object arg(String t) {
        char tag = t.charAt(0);
        String v = t.substring(1);
        switch (tag) {
            case 'i': {
                long x = Long.parseLong(v);
                return (x >= Integer.MIN_VALUE && x <= Integer.MAX_VALUE) ? (Object) (int) x : (Object) x;
            }
            case 'd': return Double.parseDouble(v);
            case 's': return unescape(v);
            case 'b': return v.equals("1");
            case 'n': return null;
            case 'a': {
                if (v.isEmpty()) return new int[0];
                String[] parts = v.split(",");
                int[] arr = new int[parts.length];
                for (int i = 0; i < parts.length; i++) arr[i] = Integer.parseInt(parts[i]);
                return arr;
            }
            default: throw new IllegalArgumentException("unknown op-arg tag '" + tag + "'");
        }
    }

    /** Mutable List<List<String>> from an array literal (cheap for javac to compile). */
    public static List<List<String>> stringLists(String[][] rows) {
        List<List<String>> out = new ArrayList<>(rows.length);
        for (String[] r : rows) out.add(new ArrayList<>(Arrays.asList(r)));
        return out;
    }

    /** Mutable List<List<Integer>> from an array literal. */
    public static List<List<Integer>> intLists(int[][] rows) {
        List<List<Integer>> out = new ArrayList<>(rows.length);
        for (int[] r : rows) {
            List<Integer> row = new ArrayList<>(r.length);
            for (int x : r) row.add(x);
            out.add(row);
        }
        return out;
    }

    /** int[][] whose rows may be empty (a graph's adjacency list): the first line
     *  is the row count, then one comma-separated line per row. */
    public static int[][] intRows(String name) {
        String[] lines = read(name).split("\n", -1);
        int k = Integer.parseInt(lines[0].strip());
        int[][] out = new int[k][];
        for (int i = 0; i < k; i++) {
            String[] parts = split(lines[i + 1]);
            out[i] = new int[parts.length];
            for (int j = 0; j < parts.length; j++) out[i][j] = Integer.parseInt(parts[j].strip());
        }
        return out;
    }

    /**
     * An array of linked lists: first line is the list count, then one
     * comma-separated line per list. The explicit count matters — empty lists at
     * either end are blank lines, which intGrid's strip() would silently drop.
     */
    public static ListNode[] lists(String name) {
        String[] lines = read(name).split("\n", -1);
        int k = Integer.parseInt(lines[0].strip());
        ListNode[] out = new ListNode[k];
        for (int i = 0; i < k; i++) {
            String[] parts = split(lines[i + 1]);
            int[] vals = new int[parts.length];
            for (int j = 0; j < parts.length; j++) vals[j] = Integer.parseInt(parts[j].strip());
            out[i] = ListNode.build(vals);
        }
        return out;
    }

    /** A tree in LeetCode level-order: comma-separated, 'null' for holes. */
    public static TreeNode tree(String name) {
        String[] parts = split(read(name));
        Integer[] vals = new Integer[parts.length];
        for (int i = 0; i < parts.length; i++) {
            String t = parts[i].strip();
            vals[i] = t.equals("null") ? null : Integer.valueOf(t);
        }
        return TreeNode.build(vals);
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
