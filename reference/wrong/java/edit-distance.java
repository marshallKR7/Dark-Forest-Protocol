class Solution {
    public int minDistance(String word1, String word2) {
        int n = Math.min(word1.length(), word2.length()), diff = 0;
        for (int i = 0; i < n; i++) if (word1.charAt(i) != word2.charAt(i)) diff++;
        return diff + Math.abs(word1.length() - word2.length());
    }
}
