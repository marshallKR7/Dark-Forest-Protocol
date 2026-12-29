import java.util.*;

class Solution {
    public int[] findOrder(int numCourses, int[][] prerequisites) {
        List<List<Integer>> next = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) next.add(new ArrayList<>());
        int[] indeg = new int[numCourses];
        for (int[] p : prerequisites) {
            next.get(p[0]).add(p[1]);
            indeg[p[1]]++;
        }
        int[] order = new int[numCourses];
        int head = 0, tail = 0;
        for (int i = 0; i < numCourses; i++) if (indeg[i] == 0) order[tail++] = i;
        while (head < tail) {
            int c = order[head++];
            for (int d : next.get(c)) if (--indeg[d] == 0) order[tail++] = d;
        }
        return tail == numCourses ? order : new int[0];
    }
}
