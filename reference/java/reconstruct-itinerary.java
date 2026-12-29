import java.util.*;

class Solution {
    private final Map<String, PriorityQueue<String>> next = new HashMap<>();
    private final LinkedList<String> route = new LinkedList<>();

    public List<String> findItinerary(List<List<String>> tickets) {
        for (List<String> t : tickets)
            next.computeIfAbsent(t.get(0), x -> new PriorityQueue<>()).add(t.get(1));
        visit("JFK");
        return route;
    }

    private void visit(String airport) {
        PriorityQueue<String> out = next.get(airport);
        while (out != null && !out.isEmpty()) visit(out.poll());
        route.addFirst(airport);
    }
}
