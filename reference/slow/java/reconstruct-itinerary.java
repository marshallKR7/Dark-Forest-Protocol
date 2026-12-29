import java.util.*;

class Solution {
    private final Map<String, List<String>> next = new HashMap<>();
    private final List<String> route = new ArrayList<>();
    private int total;

    public List<String> findItinerary(List<List<String>> tickets) {
        List<List<String>> sorted = new ArrayList<>(tickets);
        sorted.sort((a, b) -> a.get(1).compareTo(b.get(1)));
        for (List<String> t : sorted) next.computeIfAbsent(t.get(0), x -> new ArrayList<>()).add(t.get(1));
        total = tickets.size() + 1;
        route.add("JFK");
        dfs("JFK");
        return route;
    }

    private boolean dfs(String a) {
        if (route.size() == total) return true;
        List<String> out = next.get(a);
        if (out == null) return false;
        for (int i = 0; i < out.size(); i++) {
            String b = out.remove(i);
            route.add(b);
            if (dfs(b)) return true;
            route.remove(route.size() - 1);
            out.add(i, b);
        }
        return false;
    }
}
