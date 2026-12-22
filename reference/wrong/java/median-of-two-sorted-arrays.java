class Solution {
    public double findMedianSortedArrays(int[] nums1, int[] nums2) {
        int[] m = new int[nums1.length + nums2.length];
        int i = 0, j = 0, k = 0;
        while (i < nums1.length && j < nums2.length) m[k++] = nums1[i] <= nums2[j] ? nums1[i++] : nums2[j++];
        while (i < nums1.length) m[k++] = nums1[i++];
        while (j < nums2.length) m[k++] = nums2[j++];
        return m[m.length / 2];
    }
}
