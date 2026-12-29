import java.util.*;

class Solution {
    public boolean wordBreak(String s, List<String> wordDict) {
        int i = 0;
        while (i < s.length()) {
            boolean moved = false;
            for (String w : wordDict)
                if (s.startsWith(w, i)) {
                    i += w.length();
                    moved = true;
                    break;
                }
            if (!moved) return false;
        }
        return true;
    }
}
