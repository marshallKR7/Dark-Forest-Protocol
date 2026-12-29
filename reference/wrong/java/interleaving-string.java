class Solution {
    public boolean isInterleave(String s1, String s2, String s3) {
        if (s1.length() + s2.length() != s3.length()) return false;
        int i = 0, j = 0;
        for (int k = 0; k < s3.length(); k++) {
            char c = s3.charAt(k);
            if (i < s1.length() && s1.charAt(i) == c) i++;
            else if (j < s2.length() && s2.charAt(j) == c) j++;
            else return false;
        }
        return true;
    }
}
