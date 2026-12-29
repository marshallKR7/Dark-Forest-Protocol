from collections import defaultdict, deque


class Solution:
    def ladderLength(self, beginWord, endWord, wordList):
        if endWord not in wordList:
            return 0
        buckets = defaultdict(list)
        for w in wordList + [beginWord]:
            for i in range(len(w)):
                buckets[w[:i] + "*" + w[i + 1:]].append(w)
        seen = {beginWord}
        q = deque([beginWord])
        level = 1
        while q:
            for _ in range(len(q)):
                w = q.popleft()
                if w == endWord:
                    return level
                for i in range(len(w)):
                    key = w[:i] + "*" + w[i + 1:]
                    for x in buckets[key]:
                        if x not in seen:
                            seen.add(x)
                            q.append(x)
                    buckets[key] = []
            level += 1
        return 0
