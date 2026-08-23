class Solution:
    def checkInclusion(self, s1, s2):
        n, m = len(s1), len(s2)
        if n > m:
            return False
        need, win = [0] * 26, [0] * 26
        for i in range(n):
            need[ord(s1[i]) - 97] += 1
            win[ord(s2[i]) - 97] += 1
        if need == win:
            return True
        for hi in range(n, m):
            win[ord(s2[hi]) - 97] += 1
            win[ord(s2[hi - n]) - 97] -= 1
            if need == win:
                return True
        return False
