class Solution {
    public int longestCommonSubsequence(String text1, String text2) {
        int j = 0, count = 0;
        for (int i = 0; i < text1.length(); i++) {
            int at = text2.indexOf(text1.charAt(i), j);
            if (at >= 0) {
                count++;
                j = at + 1;
            }
        }
        return count;
    }
}
