import java.util.*;

class Solution {
    public int ladderLength(String beginWord, String endWord, List<String> wordList) {
        Set<String> unseen = new HashSet<>(wordList);
        if (!unseen.contains(endWord)) return 0;
        unseen.remove(beginWord);
        Deque<String> q = new ArrayDeque<>();
        q.add(beginWord);
        int level = 1;
        while (!q.isEmpty()) {
            for (int s = q.size(); s > 0; s--) {
                String w = q.poll();
                if (w.equals(endWord)) return level;
                char[] cs = w.toCharArray();
                for (int i = 0; i < cs.length; i++) {
                    char keep = cs[i];
                    for (char ch = 'a'; ch <= 'z'; ch++) {
                        if (ch == keep) continue;
                        cs[i] = ch;
                        String nxt = new String(cs);
                        if (unseen.remove(nxt)) q.add(nxt);
                    }
                    cs[i] = keep;
                }
            }
            level++;
        }
        return 0;
    }
}
