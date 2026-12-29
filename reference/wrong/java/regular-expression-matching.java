class Solution {
    public boolean isMatch(String s, String p) {
        return go(s, p, 0, 0);
    }

    private boolean go(String s, String p, int i, int j) {
        if (j == p.length()) return i == s.length();
        boolean first = i < s.length() && (p.charAt(j) == s.charAt(i) || p.charAt(j) == '.');
        if (j + 1 < p.length() && p.charAt(j + 1) == '*')
            return first && (go(s, p, i + 1, j) || go(s, p, i + 1, j + 2));
        return first && go(s, p, i + 1, j + 1);
    }
}
