class Solution {
    public int carFleet(int target, int[] position, int[] speed) {
        int fleets = 0;
        double lead = -1;
        for (int i = 0; i < position.length; i++) {
            double t = (double) (target - position[i]) / speed[i];
            if (t > lead) {
                fleets++;
                lead = t;
            }
        }
        return fleets;
    }
}
