import java.util.*;

class Solution {
    public boolean isNStraightHand(int[] hand, int groupSize) {
        if (hand.length % groupSize != 0) return false;
        Map<Integer, Integer> count = new HashMap<>();
        for (int h : hand) count.merge(h, 1, Integer::sum);
        for (int v : new ArrayList<>(count.keySet())) {
            int c = count.get(v);
            if (c == 0) continue;
            for (int w = v; w < v + groupSize; w++) {
                int have = count.getOrDefault(w, 0);
                if (have < c) return false;
                count.put(w, have - c);
            }
        }
        return true;
    }
}
