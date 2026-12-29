class Solution {
    public int numDecodings(String s) {
        int a = 1, b = s.charAt(0) == '0' ? 0 : 1;
        for (int i = 2; i <= s.length(); i++) {
            int cur = s.charAt(i - 1) == '0' ? 0 : b;
            int two = Integer.parseInt(s.substring(i - 2, i));
            if (two <= 26) cur += a;
            a = b;
            b = cur;
        }
        return b;
    }
}
