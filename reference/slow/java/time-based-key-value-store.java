import java.util.*;

class TimeMap {
    private final Map<String, List<int[]>> times = new HashMap<>();
    private final Map<String, List<String>> values = new HashMap<>();

    public TimeMap() {}

    public void set(String key, String value, int timestamp) {
        times.computeIfAbsent(key, k -> new ArrayList<>()).add(new int[]{timestamp});
        values.computeIfAbsent(key, k -> new ArrayList<>()).add(value);
    }

    public String get(String key, int timestamp) {
        List<int[]> ts = times.get(key);
        if (ts == null) return "";
        String best = "";
        for (int i = 0; i < ts.size(); i++) {
            if (ts.get(i)[0] <= timestamp) best = values.get(key).get(i);
        }
        return best;
    }
}
