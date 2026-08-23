class Solution {
    public boolean checkInclusion(String s1, String s2) {
        int n = s1.length();
        if (n > s2.length()) return false;
        for (int i = 0; i + n <= s2.length(); i++) {
            String w = s2.substring(i, i + n);
            boolean all = true;
            for (int j = 0; j < n; j++) if (w.indexOf(s1.charAt(j)) < 0) { all = false; break; }
            if (all) return true;
        }
        return false;
    }
}
