import java.util.*;

class Solution {
    public boolean wordBreak(String s, List<String> wordDict) {
        Set<String> words = new HashSet<>(wordDict);
        int longest = 0;
        for (String w : wordDict) longest = Math.max(longest, w.length());
        boolean[] ok = new boolean[s.length() + 1];
        ok[0] = true;
        for (int i = 1; i <= s.length(); i++)
            for (int len = 1; len <= Math.min(longest, i) && !ok[i]; len++)
                if (ok[i - len] && words.contains(s.substring(i - len, i))) ok[i] = true;
        return ok[s.length()];
    }
}
