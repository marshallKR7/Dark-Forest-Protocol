import java.util.*;

class Solution {
    public String minWindow(String s, String t) {
        if (t.isEmpty() || s.length() < t.length()) return "";
        int[] need = new int[128];
        for (char c : t.toCharArray()) need[c]++;

        int missing = t.length(), lo = 0, bestLen = Integer.MAX_VALUE, bestLo = 0;
        for (int hi = 0; hi < s.length(); hi++) {
            if (need[s.charAt(hi)]-- > 0) missing--;
            while (missing == 0) {
                if (hi - lo + 1 < bestLen) {
                    bestLen = hi - lo + 1;
                    bestLo = lo;
                }
                if (need[s.charAt(lo++)]++ >= 0) missing++;
            }
        }
        return bestLen == Integer.MAX_VALUE ? "" : s.substring(bestLo, bestLo + bestLen);
    }
}
