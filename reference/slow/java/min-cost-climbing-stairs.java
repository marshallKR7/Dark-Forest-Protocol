class Solution {
    private int[] cost;

    public int minCostClimbingStairs(int[] cost) {
        this.cost = cost;
        return Math.min(from(0), from(1));
    }

    private int from(int i) {
        if (i >= cost.length) return 0;
        return cost[i] + Math.min(from(i + 1), from(i + 2));
    }
}
