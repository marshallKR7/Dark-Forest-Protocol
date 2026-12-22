import java.util.*;

class LRUCache {
    private final int capacity;
    private final Map<Integer, Integer> map = new HashMap<>();
    private final LinkedList<Integer> order = new LinkedList<>();

    public LRUCache(int capacity) {
        this.capacity = capacity;
    }

    public int get(int key) {
        if (!map.containsKey(key)) return -1;
        order.remove(Integer.valueOf(key));
        order.addFirst(key);
        return map.get(key);
    }

    public void put(int key, int value) {
        if (map.containsKey(key)) order.remove(Integer.valueOf(key));
        else if (map.size() == capacity) map.remove(order.removeLast());
        order.addFirst(key);
        map.put(key, value);
    }
}
