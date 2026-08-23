class Solution {
    public int characterReplacement(String s, int k) {
        int[] count = new int[26];
        int lo = 0, maxCount = 0, best = 0;
        for (int hi = 0; hi < s.length(); hi++) {
            maxCount = Math.max(maxCount, ++count[s.charAt(hi) - 'A']);
            while ((hi - lo + 1) - maxCount > k) count[s.charAt(lo++) - 'A']--;
            best = Math.max(best, hi - lo + 1);
        }
        return best;
    }
}
