class Solution {
    public int numDistinct(String s, String t) {
        return go(s, t, 0, 0);
    }

    private int go(String s, String t, int i, int j) {
        if (j == t.length()) return 1;
        if (s.length() - i < t.length() - j) return 0;
        int ways = go(s, t, i + 1, j);
        if (s.charAt(i) == t.charAt(j)) ways += go(s, t, i + 1, j + 1);
        return ways;
    }
}
