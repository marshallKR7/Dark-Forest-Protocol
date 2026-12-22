import heapq


class Solution:
    def findKthLargest(self, nums, k):
        heap = nums[:k]
        heapq.heapify(heap)
        for v in nums[k:]:
            if v > heap[0]:
                heapq.heapreplace(heap, v)
        return heap[0]
