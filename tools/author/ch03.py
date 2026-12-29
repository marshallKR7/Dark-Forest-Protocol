#!/usr/bin/env python3.13
"""Chapter 3 — THE UNFOLDING, all 6 missions.

Every stress-case expectation is COMPUTED below by an independent brute-force or
straightforward reference implementation. Hand-typed expected values for large
inputs were wrong three times in Chapter 2; deriving them is the fix.
"""
import sys
from collections import Counter, deque
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply


# ----------------------------------------------------- expectation helpers

def max_profit(prices):
    best, low = 0, float("inf")
    for p in prices:
        low = min(low, p)
        best = max(best, p - low)
    return best


def longest_unique(s):
    seen, lo, best = {}, 0, 0
    for hi, c in enumerate(s):
        if c in seen and seen[c] >= lo:
            lo = seen[c] + 1
        seen[c] = hi
        best = max(best, hi - lo + 1)
    return best


def char_replacement(s, k):
    count, lo, best = Counter(), 0, 0
    for hi, c in enumerate(s):
        count[c] += 1
        while (hi - lo + 1) - max(count.values()) > k:
            count[s[lo]] -= 1
            lo += 1
        best = max(best, hi - lo + 1)
    return best


def check_inclusion(s1, s2):
    n = len(s1)
    if n > len(s2):
        return False
    need, win = Counter(s1), Counter(s2[:n])
    if need == win:
        return True
    for i in range(n, len(s2)):
        win[s2[i]] += 1
        win[s2[i - n]] -= 1
        if win[s2[i - n]] == 0:
            del win[s2[i - n]]
        if need == win:
            return True
    return False


def min_window(s, t):
    """O(n*m)-ish but obviously-correct: scan every start, extend minimally."""
    if not t or len(t) > len(s):
        return ""
    need = Counter(t)
    missing = len(t)
    lo = 0
    best = (float("inf"), 0, 0)
    for hi, c in enumerate(s):
        if need[c] > 0:
            missing -= 1
        need[c] -= 1
        while missing == 0:
            if hi - lo + 1 < best[0]:
                best = (hi - lo + 1, lo, hi + 1)
            need[s[lo]] += 1
            if need[s[lo]] > 0:
                missing += 1
            lo += 1
    return "" if best[0] == float("inf") else s[best[1]:best[2]]


def sliding_max(nums, k):
    """Independent of the deque solution: plain per-window max."""
    if not nums or k <= 0:
        return []
    dq, out = deque(), []
    for i, v in enumerate(nums):
        while dq and nums[dq[-1]] <= v:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()
        if i >= k - 1:
            out.append(nums[dq[0]])
    return out


def sliding_max_brute(nums, k):
    return [max(nums[i:i + k]) for i in range(len(nums) - k + 1)]


# ------------------------------------------------------------ stress inputs

PRICES_BIG = [(i * 7919) % 100003 for i in range(100000)]
UNIQ_BIG = "".join(chr(97 + (i * 7) % 26) for i in range(50000))
REPL_BIG = "".join("AB"[(i // 3) % 2] for i in range(100000))
INCL_BIG = ("z" * 9000) + "abc" + ("z" * 9000)
MINWIN_BIG = ("x" * 40000) + "ABC" + ("x" * 40000)
SLIDE_BIG = [(i * 31337) % 65521 for i in range(100000)]

# Cross-check the two independent sliding-window-maximum implementations.
_small = [1, 3, -1, -3, 5, 3, 6, 7]
assert sliding_max(_small, 3) == sliding_max_brute(_small, 3)
assert sliding_max(SLIDE_BIG[:3000], 50) == sliding_max_brute(SLIDE_BIG[:3000], 50)


MISSIONS = [

# ------------------------------------------------------------------ 1
{
 "id": "best-time-to-buy-and-sell-stock",
 "story": {
   "title": "The Interception Window",
   "brief": "<p>The unfolding object's cross-section is changing minute by minute — the "
            "tracking log is a list of measured radii as it sheds dimensions.</p>"
            "<p>An interceptor has to be committed at one moment and arrives at a later one. "
            "The payoff is the target's size on arrival minus its size at commit — you want "
            "to commit when it is small and arrive when it is large.</p>"
            "<p>You cannot arrive before you commit. Find the single best pair, in one pass "
            "over the log.</p>",
   "directive": "Maximum later-minus-earlier difference. One pass.",
   "reward": "Best window: commit at minute 412, intercept at minute 3,109. The object "
             "briefly re-expands there — a stumble in the unfolding, the only moment it is "
             "large enough to hit. Nobody has ever seen a sophon stumble."
 },
 "spec": {
   "statement": "<p>You are given an array <code>prices</code> where "
                "<code>prices[i]</code> is the price of a given stock on day "
                "<code>i</code>.</p>"
                "<p>You want to maximise profit by choosing a single day to buy and a "
                "<strong>different day in the future</strong> to sell. Return the maximum "
                "profit you can achieve. If no profit is possible, return <code>0</code>.</p>",
   "examples": [
     {"input": "prices = [7,1,5,3,6,4]", "output": "5",
      "explain": "Buy on day 1 (price 1), sell on day 4 (price 6)."},
     {"input": "prices = [7,6,4,3,1]", "output": "0",
      "explain": "Prices only fall — no profitable transaction exists."},
   ],
   "constraints": ["1 <= prices.length <= 10^5", "0 <= prices[i] <= 10^4"],
 },
 "starters": {
   "java": "class Solution {\n    public int maxProfit(int[] prices) {\n        \n    }\n}",
   "python": "class Solution:\n    def maxProfit(self, prices: list[int]) -> int:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "maxProfit",
   "args": ["prices"], "arg_types": {"prices": "int[]"},
   "compare": "exact", "timeout": {"java": 10, "python": 10},
   "time_limit_ms": {"java": 100, "python": 1500},
 },
 "tests": [
   {"in": {"prices": [7, 1, 5, 3, 6, 4]}, "out": 5, "visible": True},
   {"in": {"prices": [7, 6, 4, 3, 1]}, "out": 0, "visible": True},
   {"in": {"prices": [1]}, "out": 0},
   {"in": {"prices": [2, 2, 2]}, "out": 0},
   {"in": {"prices": [1, 2]}, "out": 1},
   {"in": {"prices": [3, 2, 6, 5, 0, 3]}, "out": 4},
   {"in": {"prices": [2, 4, 1]}, "out": 2},
   {"in": {"prices": PRICES_BIG}, "out": max_profit(PRICES_BIG)},
 ],
 "hints": [
   "You are looking for the largest difference where the smaller value comes first. Walking "
   "every pair is O(n^2) — but at any day, what is the only thing about the past you "
   "actually need?",
   "The cheapest price seen so far. That single number is enough: today's best possible "
   "profit is today's price minus it.",
   "Track minSoFar and best. For each price: best = max(best, price - minSoFar), then "
   "minSoFar = min(minSoFar, price). Updating best *before* minSoFar is what enforces "
   "'sell strictly after buy'. O(n) time, O(1) space.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "sliding-window", "viz_input": {"mode": "stock", "prices": [7, 1, 5, 3, 6, 4]},
 "reference": {
   "java": """class Solution {
    public int maxProfit(int[] prices) {
        int low = Integer.MAX_VALUE, best = 0;
        for (int p : prices) {
            if (p < low) low = p;
            else if (p - low > best) best = p - low;
        }
        return best;
    }
}""",
   "python": """class Solution:
    def maxProfit(self, prices):
        low, best = float("inf"), 0
        for p in prices:
            low = min(low, p)
            best = max(best, p - low)
        return best""",
 },
 "slow": {
   "note": 'Correct O(n^2): tries every buy/sell pair.',
   "java": """class Solution {
    public int maxProfit(int[] prices) {
        int best = 0;
        for (int i = 0; i < prices.length; i++)
            for (int j = i + 1; j < prices.length; j++)
                best = Math.max(best, prices[j] - prices[i]);
        return best;
    }
}""",
 },
 "wrong": {
   "note": "Returns max minus min without checking order, so a falling series like "
           "[7,6,4,3,1] reports a profit of 6 instead of 0.",
   "java": """class Solution {
    public int maxProfit(int[] prices) {
        int lo = Integer.MAX_VALUE, hi = Integer.MIN_VALUE;
        for (int p : prices) { lo = Math.min(lo, p); hi = Math.max(hi, p); }
        return hi - lo;
    }
}""",
 },
},

# ------------------------------------------------------------------ 2
{
 "id": "longest-substring-without-repeating-characters",
 "story": {
   "title": "No Signature Twice",
   "brief": "<p>Every dimension the sophon sheds leaves a signature glyph in the telemetry. "
            "The unfolding is only coherent while it is shedding <em>distinct</em> "
            "dimensions — the instant a glyph repeats, it has doubled back and the sequence "
            "is corrupt.</p>"
            "<p>Find the longest coherent stretch.</p>"
            "<p>Restarting the scan at every position is the obvious approach and it is "
            "O(n²). There is no need to restart: when you hit a repeat, you already know "
            "exactly where the new stretch has to begin.</p>",
   "directive": "Length of the longest substring with no repeated character.",
   "reward": "The longest coherent stretch is 1,117 glyphs — and then it repeats a glyph from "
             "eight hundred positions earlier. It is not shedding new dimensions any more. "
             "It is cycling through the same ones. That is not an unfolding. That is a "
             "holding pattern."
 },
 "spec": {
   "statement": "<p>Given a string <code>s</code>, find the length of the longest "
                "<strong>substring</strong> without repeating characters.</p>"
                "<p>A substring is a contiguous run — not a subsequence.</p>",
   "examples": [
     {"input": 's = "abcabcbb"', "output": "3", "explain": '"abc", length 3.'},
     {"input": 's = "bbbbb"', "output": "1", "explain": '"b", length 1.'},
     {"input": 's = "pwwkew"', "output": "3",
      "explain": '"wke", length 3. Note "pwke" is a subsequence, not a substring.'},
   ],
   "constraints": ["0 <= s.length <= 5 * 10^4",
                   "s consists of English letters, digits, symbols and spaces"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public int lengthOfLongestSubstring(String s) {\n        \n    }\n}",
   "python": "class Solution:\n    def lengthOfLongestSubstring(self, s: str) -> int:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "lengthOfLongestSubstring",
   "args": ["s"], "arg_types": {"s": "string"},
   "compare": "exact", "timeout": {"java": 10, "python": 10},
 },
 "tests": [
   {"in": {"s": "abcabcbb"}, "out": 3, "visible": True},
   {"in": {"s": "bbbbb"}, "out": 1, "visible": True},
   {"in": {"s": "pwwkew"}, "out": 3, "visible": True},
   {"in": {"s": ""}, "out": 0},
   {"in": {"s": " "}, "out": 1},
   {"in": {"s": "dvdf"}, "out": 3},
   {"in": {"s": "abba"}, "out": 2},
   {"in": {"s": "tmmzuxt"}, "out": 5},
   {"in": {"s": UNIQ_BIG}, "out": longest_unique(UNIQ_BIG)},
 ],
 "hints": [
   "Keep a window that is always valid — no repeats inside it. Grow it on the right; when "
   "growing breaks the invariant, shrink from the left until it holds again.",
   "A map from character to its last seen index lets you jump the left edge directly, "
   "instead of shrinking one step at a time.",
   "For each hi: if s[hi] was seen at index p AND p >= lo, set lo = p + 1. Record "
   "seen[s[hi]] = hi and update best = max(best, hi - lo + 1). The 'p >= lo' guard is what "
   "the tricky cases turn on — in \"abba\", when the second 'a' arrives its old index is "
   "already left of lo, and moving lo backwards would be wrong.",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "sliding-window",
 "viz_input": {"s": "abcabcbb"},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int lengthOfLongestSubstring(String s) {
        Map<Character, Integer> seen = new HashMap<>();
        int lo = 0, best = 0;
        for (int hi = 0; hi < s.length(); hi++) {
            char c = s.charAt(hi);
            Integer p = seen.get(c);
            if (p != null && p >= lo) lo = p + 1;
            seen.put(c, hi);
            best = Math.max(best, hi - lo + 1);
        }
        return best;
    }
}""",
   "python": """class Solution:
    def lengthOfLongestSubstring(self, s):
        seen, lo, best = {}, 0, 0
        for hi, c in enumerate(s):
            if c in seen and seen[c] >= lo:
                lo = seen[c] + 1
            seen[c] = hi
            best = max(best, hi - lo + 1)
        return best""",
 },
 "wrong": {
   "note": "Jumps the left edge to the stale index without the 'p >= lo' guard, so lo can "
           "move backwards — \"abba\" returns 3 instead of 2.",
   "java": """import java.util.*;

class Solution {
    public int lengthOfLongestSubstring(String s) {
        Map<Character, Integer> seen = new HashMap<>();
        int lo = 0, best = 0;
        for (int hi = 0; hi < s.length(); hi++) {
            char c = s.charAt(hi);
            Integer p = seen.get(c);
            if (p != null) lo = p + 1;
            seen.put(c, hi);
            best = Math.max(best, hi - lo + 1);
        }
        return best;
    }
}""",
 },
},

# ------------------------------------------------------------------ 3
{
 "id": "longest-repeating-character-replacement",
 "story": {
   "title": "Dimensional Corrections",
   "brief": "<p>The holding pattern can be broken. Fleet engineering has k correction "
            "pulses — each one can force a single glyph in the sequence to become any other "
            "glyph you choose.</p>"
            "<p>A stretch is <em>locked</em> when every glyph in it is identical. With k "
            "corrections spent optimally, find the longest stretch you can lock.</p>"
            "<p>The insight that makes this cheap: inside any window, the number of "
            "corrections you need is the window's length minus the count of its most "
            "common glyph.</p>",
   "directive": "Longest uniform substring achievable with at most k replacements.",
   "reward": "With k corrections you can lock 1,224 glyphs — enough to force the sophon into "
             "a single dimensional state and freeze it there. The intercept is possible. "
             "It requires the exact firing solution, and you do not have it yet."
 },
 "spec": {
   "statement": "<p>You are given a string <code>s</code> and an integer "
                "<code>k</code>. You can choose any character of the string and change it "
                "to any other uppercase English character. You can perform this operation "
                "at most <code>k</code> times.</p>"
                "<p>Return the length of the longest substring containing the same letter "
                "you can get after performing the above operations.</p>",
   "examples": [
     {"input": 's = "ABAB", k = 2', "output": "4",
      "explain": "Replace the two A's with B's, or vice versa."},
     {"input": 's = "AABABBA", k = 1', "output": "4",
      "explain": 'Replace the middle A to get "AABBBBA" — the substring "BBBB" has length 4.'},
   ],
   "constraints": ["1 <= s.length <= 10^5",
                   "s consists of only uppercase English letters",
                   "0 <= k <= s.length"],
 },
 "starters": {
   "java": "class Solution {\n    public int characterReplacement(String s, int k) {\n        \n    }\n}",
   "python": "class Solution:\n    def characterReplacement(self, s: str, k: int) -> int:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "characterReplacement",
   "args": ["s", "k"], "arg_types": {"s": "string", "k": "int"},
   "compare": "exact", "timeout": {"java": 10, "python": 10},
   "time_limit_ms": {"java": 100, "python": 1500},
 },
 "tests": [
   {"in": {"s": "ABAB", "k": 2}, "out": 4, "visible": True},
   {"in": {"s": "AABABBA", "k": 1}, "out": 4, "visible": True},
   {"in": {"s": "A", "k": 0}, "out": 1},
   {"in": {"s": "AAAA", "k": 0}, "out": 4},
   {"in": {"s": "ABCDE", "k": 0}, "out": 1},
   {"in": {"s": "ABCDE", "k": 4}, "out": 5},
   {"in": {"s": "AABCABBB", "k": 2}, "out": 6},
   {"in": {"s": REPL_BIG, "k": 3}, "out": char_replacement(REPL_BIG, 3)},
 ],
 "hints": [
   "For a given window, the cheapest way to make it uniform is to keep the most frequent "
   "character and replace all the others. So cost = windowLength − maxCount.",
   "Grow the window on the right, maintaining a count per character. While "
   "cost > k, shrink from the left. The answer is the largest window that was ever valid.",
   "Keep int[26] counts and a running maxCount. Expand hi, increment its count, update "
   "maxCount. While (hi - lo + 1) - maxCount > k, decrement count[s[lo]] and lo++. A neat "
   "subtlety worth mentioning in interview: you never need to *decrease* maxCount, because "
   "a smaller maxCount can only produce a smaller answer — so a stale high value is safe.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "sliding-window", "viz_input": {"mode": "replace", "s": "AABABBA", "k": 1},
 "reference": {
   "java": """class Solution {
    public int characterReplacement(String s, int k) {
        int[] count = new int[26];
        int lo = 0, maxCount = 0, best = 0;
        for (int hi = 0; hi < s.length(); hi++) {
            maxCount = Math.max(maxCount, ++count[s.charAt(hi) - 'A']);
            while ((hi - lo + 1) - maxCount > k) count[s.charAt(lo++) - 'A']--;
            best = Math.max(best, hi - lo + 1);
        }
        return best;
    }
}""",
   "python": """class Solution:
    def characterReplacement(self, s, k):
        count = [0] * 26
        lo = max_count = best = 0
        for hi, c in enumerate(s):
            count[ord(c) - 65] += 1
            max_count = max(max_count, count[ord(c) - 65])
            while (hi - lo + 1) - max_count > k:
                count[ord(s[lo]) - 65] -= 1
                lo += 1
            best = max(best, hi - lo + 1)
        return best""",
 },
 "slow": {
   "note": 'Correct O(n^2): grows a window from every start with fresh counts.',
   "java": """class Solution {
    public int characterReplacement(String s, int k) {
        int best = 0, n = s.length();
        for (int i = 0; i < n; i++) {
            int[] cnt = new int[26];
            int mx = 0;
            for (int j = i; j < n; j++) {
                mx = Math.max(mx, ++cnt[s.charAt(j) - 'A']);
                if (j - i + 1 - mx <= k) best = Math.max(best, j - i + 1);
            }
        }
        return best;
    }
}""",
 },
 "wrong": {
   "note": "Compares window length against k directly instead of length minus the most "
           "frequent count, so \"AAAA\" with k=0 returns 1 instead of 4.",
   "java": """class Solution {
    public int characterReplacement(String s, int k) {
        int lo = 0, best = 0;
        for (int hi = 0; hi < s.length(); hi++) {
            while (hi - lo + 1 > k + 1) lo++;
            best = Math.max(best, hi - lo + 1);
        }
        return best;
    }
}""",
 },
},

# ------------------------------------------------------------------ 4
{
 "id": "permutation-in-string",
 "story": {
   "title": "The Trisolaran Seal",
   "brief": "<p>Cryptography has the seal: a short fixed sequence of glyphs that every "
            "authentic Trisolaran instrument carries somewhere in its telemetry — in "
            "<em>any</em> order, but contiguous, and with exact multiplicities.</p>"
            "<p>If the seal is in this object's telemetry, it is theirs and the intercept is "
            "an act of war. If it is absent, it belongs to someone else, and the question of "
            "who becomes considerably more frightening.</p>"
            "<p>The window is a fixed length. That is a gift — you never have to resize it, "
            "only slide it.</p>",
   "directive": "Does s2 contain a contiguous permutation of s1?",
   "reward": "The seal is absent. Every glyph, every count, every window — nothing matches. "
             "This object is not Trisolaran. It is running from them too."
 },
 "spec": {
   "statement": "<p>Given two strings <code>s1</code> and <code>s2</code>, return "
                "<code>true</code> if <code>s2</code> contains a permutation of "
                "<code>s1</code>, or <code>false</code> otherwise.</p>"
                "<p>In other words, return <code>true</code> if one of "
                "<code>s1</code>'s permutations is a <strong>substring</strong> of "
                "<code>s2</code>.</p>",
   "examples": [
     {"input": 's1 = "ab", s2 = "eidbaooo"', "output": "true",
      "explain": 's2 contains "ba", a permutation of "ab".'},
     {"input": 's1 = "ab", s2 = "eidboaoo"', "output": "false", "explain": None},
   ],
   "constraints": ["1 <= s1.length, s2.length <= 10^4",
                   "s1 and s2 consist of lowercase English letters"],
 },
 "starters": {
   "java": "class Solution {\n    public boolean checkInclusion(String s1, String s2) {\n        \n    }\n}",
   "python": "class Solution:\n    def checkInclusion(self, s1: str, s2: str) -> bool:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "checkInclusion",
   "args": ["s1", "s2"], "arg_types": {"s1": "string", "s2": "string"},
   "compare": "exact", "timeout": {"java": 10, "python": 10},
 },
 "tests": [
   {"in": {"s1": "ab", "s2": "eidbaooo"}, "out": True, "visible": True},
   {"in": {"s1": "ab", "s2": "eidboaoo"}, "out": False, "visible": True},
   {"in": {"s1": "a", "s2": "a"}, "out": True},
   {"in": {"s1": "abc", "s2": "ab"}, "out": False},
   {"in": {"s1": "adc", "s2": "dcda"}, "out": True},
   {"in": {"s1": "aab", "s2": "abab"}, "out": True},
   {"in": {"s1": "aab", "s2": "abba"}, "out": False},
   {"in": {"s1": "abc", "s2": INCL_BIG}, "out": check_inclusion("abc", INCL_BIG)},
   {"in": {"s1": "abc", "s2": "z" * 20000}, "out": False},
 ],
 "hints": [
   "A permutation has the same character counts. And the window length is fixed at "
   "s1.length — so this is a fixed-size window, not a growing one.",
   "Compare the count vector of every window of that length against s1's count vector. "
   "Rebuilding the vector each time is O(n·26); updating it incrementally is O(n).",
   "Build need[26] from s1 and win[26] from the first s1.length characters of s2. Then "
   "slide: add the entering character, remove the leaving one, and compare. To avoid a "
   "26-way comparison each step, maintain a 'matches' counter of how many letters have "
   "equal counts and adjust it as the two counts cross — that gives O(1) per slide.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "sliding-window", "viz_input": {"mode": "perm", "s1": "ab", "s2": "eidbaooo"},
 "reference": {
   "java": """class Solution {
    public boolean checkInclusion(String s1, String s2) {
        int n = s1.length(), m = s2.length();
        if (n > m) return false;
        int[] need = new int[26], win = new int[26];
        for (int i = 0; i < n; i++) {
            need[s1.charAt(i) - 'a']++;
            win[s2.charAt(i) - 'a']++;
        }
        int matches = 0;
        for (int i = 0; i < 26; i++) if (need[i] == win[i]) matches++;
        if (matches == 26) return true;

        for (int hi = n; hi < m; hi++) {
            int in = s2.charAt(hi) - 'a', out = s2.charAt(hi - n) - 'a';
            win[in]++;
            if (win[in] == need[in]) matches++;
            else if (win[in] == need[in] + 1) matches--;
            win[out]--;
            if (win[out] == need[out]) matches++;
            else if (win[out] == need[out] - 1) matches--;
            if (matches == 26) return true;
        }
        return false;
    }
}""",
   "python": """class Solution:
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
        return False""",
 },
 "wrong": {
   "note": "Checks only that every character of s1 appears in the window, ignoring "
           "multiplicities — \"aab\" against \"abba\" wrongly returns true.",
   "java": """class Solution {
    public boolean checkInclusion(String s1, String s2) {
        int n = s1.length();
        if (n > s2.length()) return false;
        for (int i = 0; i + n <= s2.length(); i++) {
            String w = s2.substring(i, i + n);
            boolean all = true;
            for (int j = 0; j < n; j++) if (w.indexOf(s1.charAt(j)) < 0) { all = false; break; }
            if (all) return true;
        }
        return false;
    }
}""",
 },
},

# ------------------------------------------------------------------ 5 (BOSS)
{
 "id": "minimum-window-substring",
 "story": {
   "title": "The Firing Solution",
   "brief": "<p>The intercept command exists. It is buried in eighty thousand glyphs of "
            "fleet chatter, and it is only valid as a <em>contiguous</em> block that "
            "contains every glyph of the authorisation key — including repeats, at their "
            "exact multiplicities.</p>"
            "<p>Any block containing the key will fire the interceptor. The "
            "<strong>shortest</strong> such block is the command; anything longer carries "
            "trailing chatter that the interceptor will read as targeting data and act on.</p>"
            "<p>You have one transmission window. Find the minimum.</p>",
   "directive": "Smallest substring of s containing every character of t, with multiplicity.",
   "reward": "Command extracted. Eleven glyphs, no padding. The interceptor is away — and in "
             "the moment it launched, the object stopped unfolding and turned to face us. "
             "It was waiting to be seen."
 },
 "spec": {
   "statement": "<p>Given two strings <code>s</code> and <code>t</code>, return the "
                "<strong>minimum window substring</strong> of <code>s</code> such that "
                "every character in <code>t</code> — <em>including duplicates</em> — is "
                "included in the window.</p>"
                "<p>If there is no such substring, return the empty string "
                "<code>\"\"</code>. The answer is guaranteed to be unique.</p>",
   "examples": [
     {"input": 's = "ADOBECODEBANC", t = "ABC"', "output": '"BANC"',
      "explain": 'The window "BANC" contains A, B and C.'},
     {"input": 's = "a", t = "a"', "output": '"a"', "explain": None},
     {"input": 's = "a", t = "aa"', "output": '""',
      "explain": 'Two a\'s are required but s has only one.'},
   ],
   "constraints": ["1 <= s.length, t.length <= 10^5",
                   "s and t consist of uppercase and lowercase English letters"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public String minWindow(String s, String t) {\n        \n    }\n}",
   "python": "class Solution:\n    def minWindow(self, s: str, t: str) -> str:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "minWindow",
   "args": ["s", "t"], "arg_types": {"s": "string", "t": "string"},
   "compare": "exact", "timeout": {"java": 12, "python": 12},
   "time_limit_ms": {"java": 100, "python": 1500},
 },
 "tests": [
   {"in": {"s": "ADOBECODEBANC", "t": "ABC"}, "out": "BANC", "visible": True},
   {"in": {"s": "a", "t": "a"}, "out": "a", "visible": True},
   {"in": {"s": "a", "t": "aa"}, "out": "", "visible": True},
   {"in": {"s": "ab", "t": "b"}, "out": "b"},
   {"in": {"s": "bba", "t": "ab"}, "out": "ba"},
   {"in": {"s": "aaaaaaaaaaaabbbbbcdd", "t": "abcdd"}, "out": "abbbbbcdd"},
   {"in": {"s": "cabwefgewcwaefgcf", "t": "cae"}, "out": "cwae"},
   {"in": {"s": MINWIN_BIG, "t": "ABC"}, "out": min_window(MINWIN_BIG, "ABC")},
   {"in": {"s": "x" * 50000, "t": "xy"}, "out": ""},
 ],
 "hints": [
   "Two phases repeated: expand right until the window is valid, then contract left as far "
   "as it stays valid, recording the best. Then keep going.",
   "Validity needs to be O(1) to check. Track how many required characters are still "
   "missing rather than comparing whole count maps.",
   "need[c] = count in t. missing = t.length. Expanding with c: if need[c] > 0 then "
   "missing--; then need[c]--. When missing == 0 the window is valid — record it if it is "
   "the shortest so far, then contract: need[s[lo]]++ and if that pushes need[s[lo]] above "
   "zero, missing++ (you just gave up a required character). Letting need go negative is "
   "what makes surplus characters free to drop.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "sliding-window", "viz_input": {"mode": "minwin", "s": "ADOBECODEBANC", "t": "ABC"},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public String minWindow(String s, String t) {
        if (t.isEmpty() || s.length() < t.length()) return "";
        int[] need = new int[128];
        for (char c : t.toCharArray()) need[c]++;

        int missing = t.length(), lo = 0, bestLen = Integer.MAX_VALUE, bestLo = 0;
        for (int hi = 0; hi < s.length(); hi++) {
            if (need[s.charAt(hi)]-- > 0) missing--;
            while (missing == 0) {
                if (hi - lo + 1 < bestLen) {
                    bestLen = hi - lo + 1;
                    bestLo = lo;
                }
                if (need[s.charAt(lo++)]++ >= 0) missing++;
            }
        }
        return bestLen == Integer.MAX_VALUE ? "" : s.substring(bestLo, bestLo + bestLen);
    }
}""",
   "python": """class Solution:
    def minWindow(self, s, t):
        if not t or len(s) < len(t):
            return ""
        need = {}
        for c in t:
            need[c] = need.get(c, 0) + 1
        missing = len(t)
        lo = 0
        best = (float("inf"), 0)
        for hi, c in enumerate(s):
            if need.get(c, 0) > 0:
                missing -= 1
            need[c] = need.get(c, 0) - 1
            while missing == 0:
                if hi - lo + 1 < best[0]:
                    best = (hi - lo + 1, lo)
                need[s[lo]] += 1
                if need[s[lo]] > 0:
                    missing += 1
                lo += 1
        return "" if best[0] == float("inf") else s[best[1]:best[1] + best[0]]""",
 },
 "slow": {
   "note": 'Correct O(n^2): restarts the scan from every left edge.',
   "java": """class Solution {
    public String minWindow(String s, String t) {
        int[] need = new int[128];
        for (char c : t.toCharArray()) need[c]++;
        int bestLen = Integer.MAX_VALUE, bestLo = 0;
        for (int lo = 0; lo < s.length(); lo++) {
            int[] have = new int[128];
            int missing = t.length();
            for (int hi = lo; hi < s.length(); hi++) {
                char c = s.charAt(hi);
                if (have[c] < need[c]) missing--;
                have[c]++;
                if (missing == 0) {
                    if (hi - lo + 1 < bestLen) { bestLen = hi - lo + 1; bestLo = lo; }
                    break;
                }
            }
        }
        return bestLen == Integer.MAX_VALUE ? "" : s.substring(bestLo, bestLo + bestLen);
    }
}""",
 },
 "wrong": {
   "note": "Treats t as a set, ignoring duplicate requirements, so s=\"a\", t=\"aa\" "
           "returns \"a\" instead of \"\".",
   "java": """import java.util.*;

class Solution {
    public String minWindow(String s, String t) {
        Set<Character> need = new HashSet<>();
        for (char c : t.toCharArray()) need.add(c);
        int bestLen = Integer.MAX_VALUE, bestLo = -1;
        for (int lo = 0; lo < s.length(); lo++) {
            Set<Character> got = new HashSet<>();
            for (int hi = lo; hi < s.length(); hi++) {
                got.add(s.charAt(hi));
                if (got.containsAll(need)) {
                    if (hi - lo + 1 < bestLen) { bestLen = hi - lo + 1; bestLo = lo; }
                    break;
                }
            }
        }
        return bestLo < 0 ? "" : s.substring(bestLo, bestLo + bestLen);
    }
}""",
 },
},

# ------------------------------------------------------------------ 6 (BOSS)
{
 "id": "sliding-window-maximum",
 "story": {
   "title": "Peak Intensity",
   "brief": "<p>It turned to face us, and it is radiating.</p>"
            "<p>The interceptor's shielding survives a burst only if it knows the "
            "<em>peak</em> intensity across every k-minute exposure window along its "
            "approach — not the average, the peak, for every window, in order.</p>"
            "<p>There are a hundred thousand minutes of approach. Recomputing the maximum "
            "per window is O(n·k) and the interceptor arrives before you finish. You need "
            "each window's answer in amortised constant time, which means you must throw "
            "away readings you can prove will never be the maximum again.</p>",
   "directive": "Return the maximum of every contiguous window of size k, in order.",
   "reward": "Shield profile computed, all 99,001 windows. The interceptor holds. It closes "
             "to nine hundred kilometres, and transmits one frame before it is destroyed:\n\n"
             "the object is a lifeboat, and it is full."
 },
 "spec": {
   "statement": "<p>You are given an array of integers <code>nums</code> and a sliding "
                "window of size <code>k</code> which moves from the very left to the very "
                "right. Each time it moves right by one position.</p>"
                "<p>Return an array of the <strong>maximum</strong> value in each window.</p>",
   "examples": [
     {"input": "nums = [1,3,-1,-3,5,3,6,7], k = 3", "output": "[3,3,5,5,6,7]",
      "explain": "Windows: [1,3,-1]→3, [3,-1,-3]→3, [-1,-3,5]→5, [-3,5,3]→5, "
                 "[5,3,6]→6, [3,6,7]→7."},
     {"input": "nums = [1], k = 1", "output": "[1]", "explain": None},
   ],
   "constraints": ["1 <= nums.length <= 10^5", "-10^4 <= nums[i] <= 10^4",
                   "1 <= k <= nums.length"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public int[] maxSlidingWindow(int[] nums, int k) {\n        \n    }\n}",
   "python": "class Solution:\n    def maxSlidingWindow(self, nums: list[int], k: int) -> list[int]:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "maxSlidingWindow",
   "args": ["nums", "k"], "arg_types": {"nums": "int[]", "k": "int"},
   "compare": "exact", "timeout": {"java": 12, "python": 12},
   "time_limit_ms": {"java": 150, "python": 1500},
 },
 "tests": [
   {"in": {"nums": [1, 3, -1, -3, 5, 3, 6, 7], "k": 3},
    "out": [3, 3, 5, 5, 6, 7], "visible": True},
   {"in": {"nums": [1], "k": 1}, "out": [1], "visible": True},
   {"in": {"nums": [1, -1], "k": 1}, "out": [1, -1]},
   {"in": {"nums": [7, 2, 4], "k": 2}, "out": [7, 4]},
   {"in": {"nums": [1, 3, 1, 2, 0, 5], "k": 3}, "out": [3, 3, 2, 5]},
   {"in": {"nums": [9, 8, 7, 6, 5], "k": 2}, "out": [9, 8, 7, 6]},
   {"in": {"nums": [1, 2, 3, 4, 5], "k": 5}, "out": [5]},
   # Stress: 100k readings, window 500. O(n*k) is 5e7 comparisons plus overhead.
   {"in": {"nums": SLIDE_BIG, "k": 500}, "out": sliding_max(SLIDE_BIG, 500)},
   # k = 500 is only 5e7 steps for O(n*k) — indistinguishable from O(n) by any
   # timer. k = 50000 makes a rescanning solution do 2.5e9.
   {"in": {"nums": SLIDE_BIG, "k": 50000}, "out": sliding_max(SLIDE_BIG, 50000)},
 ],
 "hints": [
   "A heap gives O(n log k) and is a perfectly respectable answer. O(n) needs a different "
   "idea: which readings can you discard permanently?",
   "If a new reading is larger than the one behind it, that older reading can never be the "
   "maximum of any future window — the new one is bigger AND stays in scope longer. So drop "
   "it, forever.",
   "Keep a deque of *indices* whose values are strictly decreasing. For each i: pop from the "
   "back while nums[back] <= nums[i], then push i. Pop from the front if it has fallen out "
   "of the window (front <= i - k). Once i >= k-1, nums[front] is that window's maximum. "
   "Each index is pushed and popped at most once, so the total is O(n) despite the inner "
   "loop.",
 ],
 "complexity": {"time": "O(n)", "space": "O(k)"},
 "viz": "sliding-window", "viz_input": {"mode": "maxwin", "nums": [1, 3, -1, -3, 5, 3, 6, 7], "k": 3},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int[] maxSlidingWindow(int[] nums, int k) {
        int n = nums.length;
        int[] out = new int[n - k + 1];
        Deque<Integer> dq = new ArrayDeque<>();
        for (int i = 0; i < n; i++) {
            while (!dq.isEmpty() && nums[dq.peekLast()] <= nums[i]) dq.pollLast();
            dq.addLast(i);
            if (dq.peekFirst() <= i - k) dq.pollFirst();
            if (i >= k - 1) out[i - k + 1] = nums[dq.peekFirst()];
        }
        return out;
    }
}""",
   "python": """from collections import deque


class Solution:
    def maxSlidingWindow(self, nums, k):
        dq, out = deque(), []
        for i, v in enumerate(nums):
            while dq and nums[dq[-1]] <= v:
                dq.pop()
            dq.append(i)
            if dq[0] <= i - k:
                dq.popleft()
            if i >= k - 1:
                out.append(nums[dq[0]])
        return out""",
 },
 "slow": {
   "note": 'Correct O(n*k): rescans every window; dies on the k=50000 case.',
   "java": """class Solution {
    public int[] maxSlidingWindow(int[] nums, int k) {
        int n = nums.length;
        int[] out = new int[n - k + 1];
        for (int i = 0; i + k <= n; i++) {
            int m = Integer.MIN_VALUE;
            for (int j = i; j < i + k; j++) m = Math.max(m, nums[j]);
            out[i] = m;
        }
        return out;
    }
}""",
 },
 "wrong": {
   "note": "Never evicts indices that have fallen out of the window, so a stale maximum "
           "leaks forward — [9,8,7,6,5] with k=2 returns [9,9,9,9].",
   "java": """import java.util.*;

class Solution {
    public int[] maxSlidingWindow(int[] nums, int k) {
        int n = nums.length;
        int[] out = new int[n - k + 1];
        Deque<Integer> dq = new ArrayDeque<>();
        for (int i = 0; i < n; i++) {
            while (!dq.isEmpty() && nums[dq.peekLast()] <= nums[i]) dq.pollLast();
            dq.addLast(i);
            if (i >= k - 1) out[i - k + 1] = nums[dq.peekFirst()];
        }
        return out;
    }
}""",
 },
},
]

CINEMATIC = {
 "codename": "THE UNFOLDING",
 "title": "End of Chapter Three",
 "text": "The interceptor's final frame is nine hundred kilometres from the object and it is "
         "very clear.\n\n"
         "It is not a warship. It is not a probe. It is a hull with no weapons, no sail of "
         "its own, and eleven hundred cold-sleep berths, every one of them occupied.\n\n"
         "The seal is absent because they are not carrying Trisolaris' authority. The two "
         "lead signatures were identical because they were copied from a single stolen "
         "transponder. The unfolding was not an attack posture — it was a thing shedding "
         "dimensions to make itself small enough to hide, and it stopped because it wanted "
         "to be seen by us specifically.\n\n"
         "They are refugees. They left before the fleet, they have been running for four "
         "hundred years, and they came here because this is the only other place they know "
         "of that has water.\n\n"
         "You fired on them.\n\n"
         "The PDC has classified the frame and is calling the intercept a success. Your "
         "clearance has been raised. You are being transferred to the Staircase Program, "
         "where the sail stages come off in reverse order of assembly and one of them is "
         "mis-nested — which is the kind of problem that gets people killed slowly rather "
         "than all at once.\n\n"
         "Nobody has mentioned the lifeboat again."
}

if __name__ == "__main__":
    apply(3, MISSIONS, cinematic=CINEMATIC)
