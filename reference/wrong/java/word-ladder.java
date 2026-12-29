import java.util.*;

class Solution {
    public int ladderLength(String beginWord, String endWord, List<String> wordList) {
        Set<String> words = new HashSet<>(wordList);
        if (!words.contains(endWord)) return 0;
        Set<String> seen = new HashSet<>();
        seen.add(beginWord);
        return dfs(beginWord, endWord, words, seen);
    }

    private int dfs(String w, String end, Set<String> words, Set<String> seen) {
        if (w.equals(end)) return 1;
        char[] cs = w.toCharArray();
        for (int i = 0; i < cs.length; i++) {
            char keep = cs[i];
            for (char ch = 'a'; ch <= 'z'; ch++) {
                if (ch == keep) continue;
                cs[i] = ch;
                String nxt = new String(cs);
                if (words.contains(nxt) && seen.add(nxt)) {
                    int got = dfs(nxt, end, words, seen);
                    if (got > 0) return got + 1;
                }
            }
            cs[i] = keep;
        }
        return 0;
    }
}
