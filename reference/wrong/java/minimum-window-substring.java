import java.util.*;

class Solution {
    public String minWindow(String s, String t) {
        Set<Character> need = new HashSet<>();
        for (char c : t.toCharArray()) need.add(c);
        int bestLen = Integer.MAX_VALUE, bestLo = -1;
        for (int lo = 0; lo < s.length(); lo++) {
            Set<Character> got = new HashSet<>();
            for (int hi = lo; hi < s.length(); hi++) {
                got.add(s.charAt(hi));
                if (got.containsAll(need)) {
                    if (hi - lo + 1 < bestLen) { bestLen = hi - lo + 1; bestLo = lo; }
                    break;
                }
            }
        }
        return bestLo < 0 ? "" : s.substring(bestLo, bestLo + bestLen);
    }
}
