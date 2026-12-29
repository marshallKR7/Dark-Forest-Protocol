import java.util.*;

class Solution {
    public boolean isNStraightHand(int[] hand, int groupSize) {
        if (hand.length % groupSize != 0) return false;
        TreeMap<Integer, Integer> count = new TreeMap<>();
        for (int h : hand) count.merge(h, 1, Integer::sum);
        while (!count.isEmpty()) {
            int first = count.firstKey(), c = count.get(first);
            for (int v = first; v < first + groupSize; v++) {
                Integer have = count.get(v);
                if (have == null || have < c) return false;
                if (have == c) count.remove(v);
                else count.put(v, have - c);
            }
        }
        return true;
    }
}
