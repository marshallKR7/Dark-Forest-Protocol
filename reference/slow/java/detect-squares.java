import java.util.*;

class DetectSquares {
    private final List<int[]> pts = new ArrayList<>();
    private final Map<Long, Integer> count = new HashMap<>();

    public DetectSquares() {
    }

    public void add(int[] point) {
        pts.add(new int[]{point[0], point[1]});
        count.merge((long) point[0] * 2001 + point[1], 1, Integer::sum);
    }

    public int count(int[] point) {
        int qx = point[0], qy = point[1], total = 0;
        for (int i = 0; i < pts.size(); i++)
            for (int j = 0; j < pts.size(); j++) {
                if (i == j) continue;
                int[] p = pts.get(i), q = pts.get(j);
                if (p[0] == qx && q[1] == qy && p[1] != qy && Math.abs(p[1] - qy) == Math.abs(q[0] - qx))
                    total += count.getOrDefault((long) q[0] * 2001 + p[1], 0);
            }
        return total;
    }
}
