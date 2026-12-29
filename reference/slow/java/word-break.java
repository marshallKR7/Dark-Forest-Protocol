import java.util.*;

class Solution {
    public boolean wordBreak(String s, List<String> wordDict) {
        return from(s, 0, wordDict);
    }

    private boolean from(String s, int i, List<String> words) {
        if (i == s.length()) return true;
        for (String w : words)
            if (s.startsWith(w, i) && from(s, i + w.length(), words)) return true;
        return false;
    }
}
