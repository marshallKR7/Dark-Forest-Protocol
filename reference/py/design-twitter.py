import heapq


class Twitter:

    def __init__(self):
        self.clock = 0
        self.tweets = {}      # user -> [(time, tweetId)]
        self.follows = {}     # user -> set of followees

    def postTweet(self, userId, tweetId):
        self.tweets.setdefault(userId, []).append((self.clock, tweetId))
        self.clock += 1

    def getNewsFeed(self, userId):
        heap = []
        for u in self.follows.get(userId, set()) | {userId}:
            t = self.tweets.get(u)
            if t:
                heap.append((-t[-1][0], t[-1][1], u, len(t) - 1))
        heapq.heapify(heap)
        feed = []
        while heap and len(feed) < 10:
            _, tid, u, i = heapq.heappop(heap)
            feed.append(tid)
            if i:
                time, older = self.tweets[u][i - 1]
                heapq.heappush(heap, (-time, older, u, i - 1))
        return feed

    def follow(self, followerId, followeeId):
        self.follows.setdefault(followerId, set()).add(followeeId)

    def unfollow(self, followerId, followeeId):
        self.follows.get(followerId, set()).discard(followeeId)
