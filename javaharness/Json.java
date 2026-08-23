import java.lang.reflect.Array;
import java.util.*;

/**
 * Serialisation only. Java never parses JSON in this project — the Python side
 * generates test data as Java literals, so all this class has to do is emit
 * results in a form Python can json.loads(). That asymmetry is deliberate:
 * it keeps every comparator and validator in Python, defined exactly once.
 */
public final class Json {
    /** Guard against a buggy solution handing us a cyclic list. */
    private static final int MAX_NODES = 100_000;

    /** For node-returning problems: an empty list or tree serialises as [], not null. */
    public static String writeNode(Object o) {
        return o == null ? "[]" : write(o);
    }

    public static String write(Object o) {
        StringBuilder sb = new StringBuilder();
        w(o, sb);
        return sb.toString();
    }

    private static void w(Object o, StringBuilder sb) {
        if (o == null) { sb.append("null"); return; }
        if (o instanceof String s) { str(s, sb); return; }
        if (o instanceof Character c) { str(String.valueOf(c), sb); return; }
        if (o instanceof Boolean b) { sb.append(b ? "true" : "false"); return; }
        if (o instanceof Double || o instanceof Float) {
            double d = ((Number) o).doubleValue();
            if (Double.isNaN(d) || Double.isInfinite(d)) sb.append("null");
            else if (d == Math.rint(d) && Math.abs(d) < 1e15) sb.append((long) d).append(".0");
            else sb.append(d);
            return;
        }
        if (o instanceof Number n) { sb.append(n); return; }
        if (o instanceof ListNode ln) { listNode(ln, sb); return; }
        if (o instanceof TreeNode tn) { treeNode(tn, sb); return; }
        if (o instanceof GraphNode gn) { graphNode(gn, sb); return; }
        if (o instanceof RandomNode rn) { randomNode(rn, sb); return; }
        if (o instanceof Map<?, ?> m) {
            sb.append('{');
            boolean first = true;
            for (Map.Entry<?, ?> e : m.entrySet()) {
                if (!first) sb.append(',');
                str(String.valueOf(e.getKey()), sb);
                sb.append(':');
                w(e.getValue(), sb);
                first = false;
            }
            sb.append('}');
            return;
        }
        if (o instanceof Iterable<?> it) {
            sb.append('[');
            boolean first = true;
            for (Object e : it) { if (!first) sb.append(','); w(e, sb); first = false; }
            sb.append(']');
            return;
        }
        if (o.getClass().isArray()) {
            sb.append('[');
            int n = Array.getLength(o);
            for (int i = 0; i < n; i++) { if (i > 0) sb.append(','); w(Array.get(o, i), sb); }
            sb.append(']');
            return;
        }
        str(String.valueOf(o), sb);
    }

    private static void listNode(ListNode head, StringBuilder sb) {
        sb.append('[');
        int n = 0;
        for (ListNode c = head; c != null; c = c.next) {
            if (n++ > 0) sb.append(',');
            sb.append(c.val);
            if (n > MAX_NODES) { sb.append(",\"__CYCLE__\""); break; }
        }
        sb.append(']');
    }

    /** LeetCode level-order with trailing holes trimmed. */
    private static void treeNode(TreeNode root, StringBuilder sb) {
        List<Integer> out = new ArrayList<>();
        // LinkedList, not ArrayDeque: the level-order walk enqueues nulls for
        // holes and ArrayDeque rejects null elements outright.
        Deque<TreeNode> q = new LinkedList<>();
        q.add(root);
        while (!q.isEmpty()) {
            TreeNode c = q.poll();
            if (c == null) { out.add(null); continue; }
            out.add(c.val);
            q.add(c.left);
            q.add(c.right);
            if (out.size() > MAX_NODES) break;
        }
        while (!out.isEmpty() && out.get(out.size() - 1) == null) out.remove(out.size() - 1);
        w(out, sb);
    }

    /** Adjacency list ordered by val, so vals 1..n reproduce LeetCode's form. */
    private static void graphNode(GraphNode start, StringBuilder sb) {
        Map<Integer, List<Integer>> adj = new TreeMap<>();
        Set<GraphNode> seen = Collections.newSetFromMap(new IdentityHashMap<>());
        Deque<GraphNode> q = new ArrayDeque<>();
        q.add(start);
        seen.add(start);
        while (!q.isEmpty()) {
            GraphNode c = q.poll();
            List<Integer> nb = new ArrayList<>();
            for (GraphNode x : c.neighbors) {
                nb.add(x.val);
                if (seen.add(x)) q.add(x);
            }
            Collections.sort(nb);
            adj.put(c.val, nb);
        }
        w(new ArrayList<>(adj.values()), sb);
    }

    /** [[val, randomIndex], ...] with -1 for a null random pointer. */
    private static void randomNode(RandomNode head, StringBuilder sb) {
        Map<RandomNode, Integer> idx = new IdentityHashMap<>();
        int i = 0;
        for (RandomNode c = head; c != null && i <= MAX_NODES; c = c.next) idx.put(c, i++);
        List<Object> out = new ArrayList<>();
        for (RandomNode c = head; c != null; c = c.next) {
            out.add(List.of(c.val, c.random == null ? -1 : idx.getOrDefault(c.random, -1)));
        }
        w(out, sb);
    }

    private static void str(String s, StringBuilder sb) {
        sb.append('"');
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            switch (c) {
                case '"'  -> sb.append("\\\"");
                case '\\' -> sb.append("\\\\");
                case '\n' -> sb.append("\\n");
                case '\r' -> sb.append("\\r");
                case '\t' -> sb.append("\\t");
                default   -> {
                    if (c < 0x20) sb.append(String.format("\\u%04x", (int) c));
                    else sb.append(c);
                }
            }
        }
        sb.append('"');
    }

    private Json() {}
}
