class Solution {
    public int numDistinct(String s, String t) {
        int count = 0;
        for (int i = 0; i + t.length() <= s.length(); i++)
            if (s.startsWith(t, i)) count++;
        return count;
    }
}
