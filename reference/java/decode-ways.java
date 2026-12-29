class Solution {
    public int numDecodings(String s) {
        int a = 1, b = s.charAt(0) == '0' ? 0 : 1;
        for (int i = 2; i <= s.length(); i++) {
            int cur = s.charAt(i - 1) == '0' ? 0 : b;
            char p = s.charAt(i - 2), q = s.charAt(i - 1);
            if (p == '1' || (p == '2' && q <= '6')) cur += a;
            a = b;
            b = cur;
        }
        return b;
    }
}
