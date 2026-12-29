import java.util.*;

class DetectSquares {
    private final Map<Long, Integer> count = new HashMap<>();
    private final List<int[]> distinct = new ArrayList<>();

    private static long key(int x, int y) {
        return (long) x * 2001 + y;
    }

    public DetectSquares() {
    }

    public void add(int[] point) {
        long k = key(point[0], point[1]);
        if (count.merge(k, 1, Integer::sum) == 1) distinct.add(new int[]{point[0], point[1]});
    }

    public int count(int[] point) {
        int qx = point[0], qy = point[1], total = 0;
        for (int[] p : distinct) {
            int px = p[0], py = p[1];
            if (Math.abs(px - qx) != Math.abs(py - qy) || px == qx) continue;
            total += count.get(key(px, py))
                   * count.getOrDefault(key(px, qy), 0)
                   * count.getOrDefault(key(qx, py), 0);
        }
        return total;
    }
}
