import java.util.*;

class Solution {
    private int best = 0;

    public int ladderLength(String beginWord, String endWord, List<String> wordList) {
        Set<String> words = new HashSet<>(wordList);
        if (!words.contains(endWord)) return 0;
        Set<String> path = new HashSet<>();
        path.add(beginWord);
        explore(beginWord, endWord, words, path, 1);
        return best;
    }

    private void explore(String w, String end, Set<String> words, Set<String> path, int len) {
        if (w.equals(end)) {
            if (best == 0 || len < best) best = len;
            return;
        }
        char[] cs = w.toCharArray();
        for (int i = 0; i < cs.length; i++) {
            char keep = cs[i];
            for (char ch = 'a'; ch <= 'z'; ch++) {
                if (ch == keep) continue;
                cs[i] = ch;
                String nxt = new String(cs);
                if (words.contains(nxt) && path.add(nxt)) {
                    explore(nxt, end, words, path, len + 1);
                    path.remove(nxt);
                }
            }
            cs[i] = keep;
        }
    }
}
