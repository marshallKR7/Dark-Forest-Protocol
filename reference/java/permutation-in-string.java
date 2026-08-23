class Solution {
    public boolean checkInclusion(String s1, String s2) {
        int n = s1.length(), m = s2.length();
        if (n > m) return false;
        int[] need = new int[26], win = new int[26];
        for (int i = 0; i < n; i++) {
            need[s1.charAt(i) - 'a']++;
            win[s2.charAt(i) - 'a']++;
        }
        int matches = 0;
        for (int i = 0; i < 26; i++) if (need[i] == win[i]) matches++;
        if (matches == 26) return true;

        for (int hi = n; hi < m; hi++) {
            int in = s2.charAt(hi) - 'a', out = s2.charAt(hi - n) - 'a';
            win[in]++;
            if (win[in] == need[in]) matches++;
            else if (win[in] == need[in] + 1) matches--;
            win[out]--;
            if (win[out] == need[out]) matches++;
            else if (win[out] == need[out] - 1) matches--;
            if (matches == 26) return true;
        }
        return false;
    }
}
