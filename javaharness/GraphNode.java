import java.util.*;

/** Clone Graph's node. LeetCode calls it Node; vals are 1..n. */
public class GraphNode {
    public int val;
    public List<GraphNode> neighbors;
    public GraphNode() { this.neighbors = new ArrayList<>(); }
    public GraphNode(int val) { this.val = val; this.neighbors = new ArrayList<>(); }
    public GraphNode(int val, ArrayList<GraphNode> neighbors) {
        this.val = val; this.neighbors = neighbors;
    }

    /** adj[i] holds the 1-based neighbours of node i+1. */
    public static GraphNode build(int[][] adj) {
        if (adj.length == 0) return null;
        GraphNode[] nodes = new GraphNode[adj.length + 1];
        for (int i = 1; i <= adj.length; i++) nodes[i] = new GraphNode(i);
        for (int i = 1; i <= adj.length; i++)
            for (int nb : adj[i - 1]) nodes[i].neighbors.add(nodes[nb]);
        return nodes[1];
    }

    /** Renumbers every reachable node, so an aliased "clone" serialises wrong. */
    public static void poison(GraphNode start) {
        if (start == null) return;
        Set<GraphNode> seen = Collections.newSetFromMap(new IdentityHashMap<>());
        Deque<GraphNode> q = new ArrayDeque<>();
        q.add(start); seen.add(start);
        while (!q.isEmpty()) {
            GraphNode c = q.poll();
            c.val = -c.val;
            for (GraphNode nb : c.neighbors) if (seen.add(nb)) q.add(nb);
        }
    }
}
