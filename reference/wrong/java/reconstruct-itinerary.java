import java.util.*;

class Solution {
    public List<String> findItinerary(List<List<String>> tickets) {
        Map<String, PriorityQueue<String>> next = new HashMap<>();
        for (List<String> t : tickets)
            next.computeIfAbsent(t.get(0), x -> new PriorityQueue<>()).add(t.get(1));
        List<String> route = new ArrayList<>();
        String cur = "JFK";
        route.add(cur);
        while (next.containsKey(cur) && !next.get(cur).isEmpty()) {
            cur = next.get(cur).poll();
            route.add(cur);
        }
        return route;
    }
}
