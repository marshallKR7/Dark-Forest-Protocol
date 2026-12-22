class Solution {
    public String minWindow(String s, String t) {
        int[] need = new int[128];
        for (char c : t.toCharArray()) need[c]++;
        int bestLen = Integer.MAX_VALUE, bestLo = 0;
        for (int lo = 0; lo < s.length(); lo++) {
            int[] have = new int[128];
            int missing = t.length();
            for (int hi = lo; hi < s.length(); hi++) {
                char c = s.charAt(hi);
                if (have[c] < need[c]) missing--;
                have[c]++;
                if (missing == 0) {
                    if (hi - lo + 1 < bestLen) { bestLen = hi - lo + 1; bestLo = lo; }
                    break;
                }
            }
        }
        return bestLen == Integer.MAX_VALUE ? "" : s.substring(bestLo, bestLo + bestLen);
    }
}
