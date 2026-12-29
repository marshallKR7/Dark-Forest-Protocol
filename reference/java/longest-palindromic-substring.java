class Solution {
    public String longestPalindrome(String s) {
        int bestLo = 0, bestLen = 1;
        for (int c = 0; c < 2 * s.length() - 1; c++) {
            int lo = c / 2, hi = (c + 1) / 2;
            while (lo >= 0 && hi < s.length() && s.charAt(lo) == s.charAt(hi)) {
                lo--;
                hi++;
            }
            if (hi - lo - 1 > bestLen) {
                bestLen = hi - lo - 1;
                bestLo = lo + 1;
            }
        }
        return s.substring(bestLo, bestLo + bestLen);
    }
}
