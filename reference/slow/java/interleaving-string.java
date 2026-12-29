class Solution {
    public boolean isInterleave(String s1, String s2, String s3) {
        if (s1.length() + s2.length() != s3.length()) return false;
        return go(s1, s2, s3, 0, 0);
    }

    private boolean go(String a, String b, String c, int i, int j) {
        if (i + j == c.length()) return true;
        char x = c.charAt(i + j);
        return (i < a.length() && a.charAt(i) == x && go(a, b, c, i + 1, j))
            || (j < b.length() && b.charAt(j) == x && go(a, b, c, i, j + 1));
    }
}
