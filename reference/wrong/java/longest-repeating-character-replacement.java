class Solution {
    public int characterReplacement(String s, int k) {
        int lo = 0, best = 0;
        for (int hi = 0; hi < s.length(); hi++) {
            while (hi - lo + 1 > k + 1) lo++;
            best = Math.max(best, hi - lo + 1);
        }
        return best;
    }
}
