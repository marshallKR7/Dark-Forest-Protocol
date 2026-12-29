from collections import Counter


class Solution:
    def isNStraightHand(self, hand, groupSize):
        if len(hand) % groupSize:
            return False
        count = Counter(hand)
        for v in sorted(count):
            c = count[v]
            if c:
                for w in range(v, v + groupSize):
                    if count[w] < c:
                        return False
                    count[w] -= c
        return True
