import java.util.*;

class MedianFinder {
    private final List<Integer> all = new ArrayList<>();

    public MedianFinder() {}

    public void addNum(int num) {
        all.add(num);
    }

    public double findMedian() {
        Collections.sort(all);
        int n = all.size();
        if (n % 2 == 1) return all.get(n / 2);
        return (all.get(n / 2 - 1) + all.get(n / 2)) / 2.0;
    }
}
