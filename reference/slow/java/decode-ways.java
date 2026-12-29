class Solution {
    public int numDecodings(String s) {
        return ways(s, 0);
    }

    private int ways(String s, int i) {
        if (i == s.length()) return 1;
        if (s.charAt(i) == '0') return 0;
        int total = ways(s, i + 1);
        if (i + 1 < s.length() && (s.charAt(i) == '1' || (s.charAt(i) == '2' && s.charAt(i + 1) <= '6')))
            total += ways(s, i + 2);
        return total;
    }
}
