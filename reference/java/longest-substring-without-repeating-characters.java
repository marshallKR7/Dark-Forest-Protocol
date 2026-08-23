import java.util.*;

class Solution {
    public int lengthOfLongestSubstring(String s) {
        Map<Character, Integer> seen = new HashMap<>();
        int lo = 0, best = 0;
        for (int hi = 0; hi < s.length(); hi++) {
            char c = s.charAt(hi);
            Integer p = seen.get(c);
            if (p != null && p >= lo) lo = p + 1;
            seen.put(c, hi);
            best = Math.max(best, hi - lo + 1);
        }
        return best;
    }
}
