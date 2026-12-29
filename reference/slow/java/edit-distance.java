class Solution {
    public int minDistance(String word1, String word2) {
        return go(word1, word2, 0, 0);
    }

    private int go(String a, String b, int i, int j) {
        if (i == a.length()) return b.length() - j;
        if (j == b.length()) return a.length() - i;
        if (a.charAt(i) == b.charAt(j)) return go(a, b, i + 1, j + 1);
        return 1 + Math.min(go(a, b, i + 1, j + 1), Math.min(go(a, b, i + 1, j), go(a, b, i, j + 1)));
    }
}
