import java.util.*;

class Twitter {
    private int clock = 0;
    private final Map<Integer, List<int[]>> tweets = new HashMap<>();
    private final Map<Integer, Set<Integer>> follows = new HashMap<>();

    public Twitter() {}

    public void postTweet(int userId, int tweetId) {
        tweets.computeIfAbsent(userId, u -> new ArrayList<>()).add(new int[]{clock++, tweetId});
    }

    public List<Integer> getNewsFeed(int userId) {
        List<int[]> all = new ArrayList<>(tweets.getOrDefault(userId, List.of()));
        for (int u : follows.getOrDefault(userId, Set.of())) all.addAll(tweets.getOrDefault(u, List.of()));
        all.sort((a, b) -> Integer.compare(b[0], a[0]));
        List<Integer> feed = new ArrayList<>();
        for (int i = 0; i < Math.min(10, all.size()); i++) feed.add(all.get(i)[1]);
        return feed;
    }

    public void follow(int followerId, int followeeId) {
        follows.computeIfAbsent(followerId, u -> new HashSet<>()).add(followeeId);
    }

    public void unfollow(int followerId, int followeeId) {
        follows.get(followerId).remove(followeeId);
    }
}
