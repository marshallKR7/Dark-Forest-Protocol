import java.util.*;

class Trie {
    private final Set<String> words = new HashSet<>();
    private final List<String> all = new ArrayList<>();

    public Trie() {
    }

    public void insert(String word) {
        if (words.add(word)) all.add(word);
    }

    public boolean search(String word) {
        return words.contains(word);
    }

    public boolean startsWith(String prefix) {
        for (String w : all) if (w.startsWith(prefix)) return true;
        return false;
    }
}
