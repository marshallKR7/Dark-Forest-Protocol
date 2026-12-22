class Solution {
    public int characterReplacement(String s, int k) {
        int best = 0, n = s.length();
        for (int i = 0; i < n; i++) {
            int[] cnt = new int[26];
            int mx = 0;
            for (int j = i; j < n; j++) {
                mx = Math.max(mx, ++cnt[s.charAt(j) - 'A']);
                if (j - i + 1 - mx <= k) best = Math.max(best, j - i + 1);
            }
        }
        return best;
    }
}
