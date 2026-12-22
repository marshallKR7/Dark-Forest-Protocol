import java.util.*;

class TimeMap {
    private final Map<String, String> latest = new HashMap<>();

    public TimeMap() {}

    public void set(String key, String value, int timestamp) {
        latest.put(key, value);
    }

    public String get(String key, int timestamp) {
        return latest.getOrDefault(key, "");
    }
}
