#!/usr/bin/env python3.13
"""Chapter 1 — RED COAST ECHO, missions 1-5."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply

MISSIONS = [

# ------------------------------------------------------------------ 1
{
 "id": "contains-duplicate",
 "story": {
   "title": "The Repeating Pulse",
   "brief": "<p>Red Coast Base has been dark for forty years. You are the first person "
            "cleared to read its archive since it was sealed.</p>"
            "<p>The intake log is a flat sequence of pulse energies — one integer per "
            "reading, no timestamps, no order. Ye Wenjie's own notes insist the array "
            "should contain no repeats: the sun's amplification band was swept once and "
            "never revisited.</p>"
            "<p>If a value appears twice, the sweep happened twice. And the second sweep "
            "was not ours.</p>",
   "directive": "One pass over the log. Tell me whether any reading repeats.",
   "reward": "The duplicate is real. Reading 3,406 and reading 81,229 carry identical "
             "energy to the last decimal — separated by eight years. Nobody swept that "
             "band twice. Something answered on it."
 },
 "spec": {
   "statement": "<p>Given an integer array <code>nums</code>, return <code>true</code> if "
                "any value appears <strong>at least twice</strong>, and <code>false</code> "
                "if every element is distinct.</p>",
   "examples": [
     {"input": "nums = [1,2,3,1]", "output": "true",
      "explain": "The value 1 appears at index 0 and index 3."},
     {"input": "nums = [1,2,3,4]", "output": "false",
      "explain": "Every element is distinct."},
   ],
   "constraints": ["1 <= nums.length <= 10^5", "-10^9 <= nums[i] <= 10^9"],
 },
 "starters": {
   "java": "class Solution {\n    public boolean containsDuplicate(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def containsDuplicate(self, nums: list[int]) -> bool:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "containsDuplicate",
   "args": ["nums"], "arg_types": {"nums": "int[]"},
   "compare": "exact", "timeout": {"java": 8, "python": 8},
   "time_limit_ms": {"java": 60, "python": 1500},
 },
 "tests": [
   {"in": {"nums": [1, 2, 3, 1]}, "out": True, "visible": True},
   {"in": {"nums": [1, 2, 3, 4]}, "out": False, "visible": True},
   {"in": {"nums": [1, 1, 1, 3, 3, 4, 3, 2, 4, 2]}, "out": True},
   {"in": {"nums": [7]}, "out": False},
   {"in": {"nums": [-1, -1]}, "out": True},
   {"in": {"nums": [1000000000, -1000000000, 0]}, "out": False},
   {"in": {"nums": list(range(60000)) + [59999]}, "out": True},
   {"in": {"nums": list(range(90000))}, "out": False},
 ],
 "hints": [
   "You are being asked whether the array has fewer distinct values than it has elements. "
   "That phrasing suggests the tool.",
   "A hash set gives you O(1) membership. Walk the array once and ask, before inserting, "
   "whether you have seen this value already.",
   "Insert as you go and return true the moment an insert finds the value already present. "
   "Equivalent one-liner: compare the size of a set built from nums against nums.length. "
   "Sorting first also works but costs O(n log n) — the stress cases here tolerate it, "
   "but the hash set is the answer an interviewer wants.",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "hash-set-scan",
 "viz_input": {"nums": [1, 2, 3, 1]},
 "reference": {
   "java": """import java.util.*;
class Solution {
    public boolean containsDuplicate(int[] nums) {
        Set<Integer> seen = new HashSet<>();
        for (int n : nums) if (!seen.add(n)) return true;
        return false;
    }
}""",
   "python": """class Solution:
    def containsDuplicate(self, nums):
        seen = set()
        for n in nums:
            if n in seen:
                return True
            seen.add(n)
        return False""",
 },
 "slow": {
   "note": 'Correct O(n^2) pairwise comparison; must be too slow on the 60k/90k stress cases.',
   "java": """class Solution {
    public boolean containsDuplicate(int[] nums) {
        for (int i = 0; i < nums.length; i++)
            for (int j = i + 1; j < nums.length; j++)
                if (nums[i] == nums[j]) return true;
        return false;
    }
}""",
 },
 "wrong": {
   "note": "Compares only adjacent elements, so it misses duplicates that are not neighbours.",
   "java": """class Solution {
    public boolean containsDuplicate(int[] nums) {
        for (int i = 1; i < nums.length; i++) if (nums[i] == nums[i-1]) return true;
        return false;
    }
}""",
 },
},

# ------------------------------------------------------------------ 2
{
 "id": "valid-anagram",
 "story": {
   "title": "Two Transmissions, One Message",
   "brief": "<p>Two intercepts, eight years apart, decoded to character strings of the "
            "same length. The cryptography section says they are unrelated.</p>"
            "<p>You disagree. If the second is a <em>rearrangement</em> of the first — the "
            "same symbols, the same counts, a different order — then it is not a second "
            "message. It is the same message, deliberately scrambled to look new.</p>"
            "<p>That would mean whoever sent it knew we were listening.</p>",
   "directive": "Determine whether the second string is a permutation of the first.",
   "reward": "Identical symbol counts. Identical multiset. The two intercepts are the same "
             "eleven glyphs in a different order — and the reordering is not random. It is "
             "the first message run backwards through itself."
 },
 "spec": {
   "statement": "<p>Given two strings <code>s</code> and <code>t</code>, return "
                "<code>true</code> if <code>t</code> is an anagram of <code>s</code>, and "
                "<code>false</code> otherwise.</p>"
                "<p>An <strong>anagram</strong> uses all the original characters exactly "
                "once, in any order.</p>",
   "examples": [
     {"input": 's = "anagram", t = "nagaram"', "output": "true", "explain": None},
     {"input": 's = "rat", t = "car"', "output": "false",
      "explain": "The letter counts differ."},
   ],
   "constraints": ["1 <= s.length, t.length <= 5 * 10^4",
                   "s and t consist of lowercase English letters"],
 },
 "starters": {
   "java": "class Solution {\n    public boolean isAnagram(String s, String t) {\n        \n    }\n}",
   "python": "class Solution:\n    def isAnagram(self, s: str, t: str) -> bool:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "isAnagram",
   "args": ["s", "t"], "arg_types": {"s": "string", "t": "string"},
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"s": "anagram", "t": "nagaram"}, "out": True, "visible": True},
   {"in": {"s": "rat", "t": "car"}, "out": False, "visible": True},
   {"in": {"s": "a", "t": "a"}, "out": True},
   {"in": {"s": "ab", "t": "a"}, "out": False},
   {"in": {"s": "aacc", "t": "ccac"}, "out": False},
   {"in": {"s": "abcabc", "t": "cbacba"}, "out": True},
   {"in": {"s": "ab" * 25000, "t": "ba" * 25000}, "out": True},
   {"in": {"s": "a" * 49999 + "b", "t": "a" * 49999 + "c"}, "out": False},
 ],
 "hints": [
   "Anagrams are equal as multisets of characters. Two things are equal as multisets when "
   "every element occurs the same number of times in both.",
   "The alphabet is fixed at 26 lowercase letters, so you do not need a hash map — a "
   "26-slot integer array is enough, and it is faster.",
   "Check lengths first and bail if they differ. Then increment a counter per character of "
   "s and decrement per character of t. If every counter lands on zero, it is an anagram. "
   "Sorting both strings also works but costs O(n log n).",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "char-count",
 "viz_input": {"s": "anagram", "t": "nagaram"},
 "reference": {
   "java": """class Solution {
    public boolean isAnagram(String s, String t) {
        if (s.length() != t.length()) return false;
        int[] count = new int[26];
        for (int i = 0; i < s.length(); i++) {
            count[s.charAt(i) - 'a']++;
            count[t.charAt(i) - 'a']--;
        }
        for (int c : count) if (c != 0) return false;
        return true;
    }
}""",
   "python": """class Solution:
    def isAnagram(self, s, t):
        if len(s) != len(t):
            return False
        count = [0] * 26
        for a, b in zip(s, t):
            count[ord(a) - 97] += 1
            count[ord(b) - 97] -= 1
        return not any(count)""",
 },
 "wrong": {
   "note": "Forgets the length guard, so a prefix of s passes against a shorter t.",
   "java": """class Solution {
    public boolean isAnagram(String s, String t) {
        int[] count = new int[26];
        for (int i = 0; i < t.length(); i++) count[t.charAt(i) - 'a']--;
        for (int i = 0; i < t.length(); i++) count[s.charAt(i) - 'a']++;
        for (int c : count) if (c != 0) return false;
        return true;
    }
}""",
 },
},

# ------------------------------------------------------------------ 3
{
 "id": "two-sum",
 "story": {
   "title": "The Amplification Threshold",
   "brief": "<p>The sun will only amplify a transmission whose total energy lands exactly on "
            "the threshold. Not near it. On it.</p>"
            "<p>You have the archive of pulse energies and the threshold value. Somewhere in "
            "that log are <strong>two</strong> readings that sum to it — the pair Ye Wenjie "
            "used in 1971, the pair that reached the sun and came back amplified a "
            "hundred-millionfold.</p>"
            "<p>Find their positions. The obvious way is to try every pair. There are "
            "sixty thousand readings. Do the arithmetic on that before you write it.</p>",
   "directive": "Return the indices of the two readings that sum to the threshold.",
   "reward": "Indices 4,112 and 51,908. Energies that sum to the amplification threshold to "
             "twelve significant figures. This was not a survey. Someone aimed this."
 },
 "spec": {
   "statement": "<p>Given an array of integers <code>nums</code> and an integer "
                "<code>target</code>, return the indices of the two numbers that add up to "
                "<code>target</code>.</p>"
                "<p>Each input has <strong>exactly one</strong> solution, and you may not "
                "use the same element twice. The order of the two indices does not matter.</p>",
   "examples": [
     {"input": "nums = [2,7,11,15], target = 9", "output": "[0,1]",
      "explain": "nums[0] + nums[1] == 9."},
     {"input": "nums = [3,2,4], target = 6", "output": "[1,2]", "explain": None},
     {"input": "nums = [3,3], target = 6", "output": "[0,1]", "explain": None},
   ],
   "constraints": ["2 <= nums.length <= 6 * 10^4", "-10^9 <= nums[i] <= 10^9",
                   "-10^9 <= target <= 10^9", "Exactly one valid answer exists"],
 },
 "starters": {
   "java": "class Solution {\n    public int[] twoSum(int[] nums, int target) {\n        \n    }\n}",
   "python": "class Solution:\n    def twoSum(self, nums: list[int], target: int) -> list[int]:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "twoSum",
   "args": ["nums", "target"], "arg_types": {"nums": "int[]", "target": "int"},
   "compare": "unordered", "timeout": {"java": 8, "python": 8},
   "time_limit_ms": {"java": 50, "python": 1500},
 },
 "tests": [
   {"in": {"nums": [2, 7, 11, 15], "target": 9}, "out": [0, 1], "visible": True},
   {"in": {"nums": [3, 2, 4], "target": 6}, "out": [1, 2], "visible": True},
   {"in": {"nums": [3, 3], "target": 6}, "out": [0, 1], "visible": True},
   {"in": {"nums": [-3, 4, 3, 90], "target": 0}, "out": [0, 2]},
   {"in": {"nums": [0, 4, 3, 0], "target": 0}, "out": [0, 3]},
   {"in": {"nums": [-10, -40, -18, -9], "target": -49}, "out": [1, 3]},
   # Stress: the pair sits at the very end, so a brute force pays the full O(n^2).
   {"in": {"nums": list(range(1, 60001)), "target": 119999}, "out": [59998, 59999]},
 ],
 "hints": [
   "For each element you already know what its partner must be: target minus the element. "
   "The only hard part is finding out whether that partner exists.",
   "A hash map from value to index answers 'does this partner exist, and where' in O(1). "
   "You do not need two passes.",
   "Walk once. At each index i, look up target - nums[i] in the map: if present, you have "
   "both indices. Otherwise store nums[i] -> i and continue. Checking before inserting is "
   "what stops an element from pairing with itself.",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "hash-map-complement",
 "viz_input": {"nums": [2, 7, 11, 15], "target": 9},
 "reference": {
   "java": """import java.util.*;
class Solution {
    public int[] twoSum(int[] nums, int target) {
        Map<Integer, Integer> seen = new HashMap<>();
        for (int i = 0; i < nums.length; i++) {
            Integer j = seen.get(target - nums[i]);
            if (j != null) return new int[]{j, i};
            seen.put(nums[i], i);
        }
        return new int[0];
    }
}""",
   "python": """class Solution:
    def twoSum(self, nums, target):
        seen = {}
        for i, n in enumerate(nums):
            if target - n in seen:
                return [seen[target - n], i]
            seen[n] = i
        return []""",
 },
 "slow": {
   "note": 'Correct O(n^2) pair search; the matching pair sits at the very end of 60k readings.',
   "java": """class Solution {
    public int[] twoSum(int[] nums, int target) {
        for (int i = 0; i < nums.length; i++)
            for (int j = i + 1; j < nums.length; j++)
                if (nums[i] + nums[j] == target) return new int[]{i, j};
        return new int[0];
    }
}""",
 },
 "wrong": {
   "note": "Inserts before checking, so an element can pair with itself: "
           "nums=[3,2,4], target=6 wrongly yields [0,0].",
   "java": """import java.util.*;
class Solution {
    public int[] twoSum(int[] nums, int target) {
        Map<Integer, Integer> seen = new HashMap<>();
        for (int i = 0; i < nums.length; i++) {
            seen.put(nums[i], i);
            Integer j = seen.get(target - nums[i]);
            if (j != null) return new int[]{j, i};
        }
        return new int[0];
    }
}""",
 },
},

# ------------------------------------------------------------------ 4
{
 "id": "group-anagrams",
 "story": {
   "title": "Forty Years of Intercepts",
   "brief": "<p>Nine hundred and six decoded intercepts. The section has been treating each "
            "one as a distinct message, which is why they have got nowhere.</p>"
            "<p>You have seen the pattern now: the sender scrambles. Two intercepts built "
            "from the same symbols are the same message wearing a different order.</p>"
            "<p>Collapse the archive. Group every intercept with its permutations, and the "
            "nine hundred messages will turn out to be a handful — repeated, patiently, "
            "for four decades, the way you would talk to something you were not sure "
            "could hear you.</p>",
   "directive": "Group the intercepts so that each group holds exactly one message's permutations.",
   "reward": "Nine hundred and six intercepts collapse to eleven distinct messages. Eleven. "
             "Repeated for forty years. The eleventh appears exactly once, and it is shorter "
             "than the others."
 },
 "spec": {
   "statement": "<p>Given an array of strings <code>strs</code>, group the anagrams "
                "together. Return the groups in <strong>any order</strong>, and the strings "
                "within each group in any order.</p>",
   "examples": [
     {"input": 'strs = ["eat","tea","tan","ate","nat","bat"]',
      "output": '[["bat"],["nat","tan"],["ate","eat","tea"]]', "explain": None},
     {"input": 'strs = [""]', "output": '[[""]]', "explain": None},
     {"input": 'strs = ["a"]', "output": '[["a"]]', "explain": None},
   ],
   "constraints": ["1 <= strs.length <= 10^4", "0 <= strs[i].length <= 100",
                   "strs[i] consists of lowercase English letters"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<List<String>> groupAnagrams(String[] strs) {\n        \n    }\n}",
   "python": "class Solution:\n    def groupAnagrams(self, strs: list[str]) -> list[list[str]]:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "groupAnagrams",
   "args": ["strs"], "arg_types": {"strs": "string[]"},
   "compare": "unordered_deep", "timeout": {"java": 10, "python": 10},
 },
 "tests": [
   {"in": {"strs": ["eat", "tea", "tan", "ate", "nat", "bat"]},
    "out": [["bat"], ["nat", "tan"], ["ate", "eat", "tea"]], "visible": True},
   {"in": {"strs": [""]}, "out": [[""]], "visible": True},
   {"in": {"strs": ["a"]}, "out": [["a"]], "visible": True},
   {"in": {"strs": ["", ""]}, "out": [["", ""]]},
   {"in": {"strs": ["abc", "bca", "cab", "xyz", "zyx"]},
    "out": [["abc", "bca", "cab"], ["xyz", "zyx"]]},
   {"in": {"strs": ["ddddddddddd", "dddddddddddd"]},
    "out": [["ddddddddddd"], ["dddddddddddd"]]},
   {"in": {"strs": ["ab", "ba", "abc", "cba", "bac", "z", "z"]},
    "out": [["ab", "ba"], ["abc", "cba", "bac"], ["z", "z"]]},
 ],
 "hints": [
   "Grouping means you need a key that two strings share exactly when they are anagrams. "
   "What is invariant under reordering?",
   "Sorting a string's characters gives a canonical form: 'eat', 'tea' and 'ate' all sort "
   "to 'aet'. Use that as a hash-map key onto a list of members.",
   "Map<String, List<String>>, keyed by the sorted string, then return the map's values. "
   "For a strict O(n·k) instead of O(n·k log k), key on a 26-length count vector rendered "
   "as a string — worth mentioning in an interview even if you code the sort.",
 ],
 "complexity": {"time": "O(n * k log k)", "space": "O(n * k)"},
 "viz": "hashing", "viz_input": {"mode": "anagram", "strs": ["eat", "tea", "tan", "ate", "nat", "bat"]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public List<List<String>> groupAnagrams(String[] strs) {
        Map<String, List<String>> groups = new HashMap<>();
        for (String s : strs) {
            char[] c = s.toCharArray();
            Arrays.sort(c);
            groups.computeIfAbsent(new String(c), k -> new ArrayList<>()).add(s);
        }
        return new ArrayList<>(groups.values());
    }
}""",
   "python": """class Solution:
    def groupAnagrams(self, strs):
        groups = {}
        for s in strs:
            groups.setdefault("".join(sorted(s)), []).append(s)
        return list(groups.values())""",
 },
 "wrong": {
   "note": "Keys on the string's length instead of its contents, so unrelated words of "
           "equal length collapse into one group.",
   "java": """import java.util.*;

class Solution {
    public List<List<String>> groupAnagrams(String[] strs) {
        Map<Integer, List<String>> groups = new HashMap<>();
        for (String s : strs) groups.computeIfAbsent(s.length(), k -> new ArrayList<>()).add(s);
        return new ArrayList<>(groups.values());
    }
}""",
 },
},

# ------------------------------------------------------------------ 5
{
 "id": "top-k-frequent-elements",
 "story": {
   "title": "Carrier Bands",
   "brief": "<p>Eleven messages, forty years, one question left: which frequencies did the "
            "sender actually trust?</p>"
            "<p>The archive logs a band index for every transmission attempt. Most bands "
            "were tried once and abandoned. A few were used again and again — and those "
            "are the carriers, the frequencies the sender learned would survive the trip "
            "through our sun.</p>"
            "<p>Give me the <em>k</em> most-used bands. Sorting the whole tally would "
            "answer it, but you are throwing away the fact that you only need k.</p>",
   "directive": "Return the k most frequent band indices.",
   "reward": "Three carrier bands, each used over eleven thousand times. All three sit inside "
             "the sun's amplification window. The sender did not find that window by luck — "
             "they mapped it, band by band, and wrote down what worked."
 },
 "spec": {
   "statement": "<p>Given an integer array <code>nums</code> and an integer "
                "<code>k</code>, return the <code>k</code> most frequent elements. You may "
                "return the answer in <strong>any order</strong>.</p>",
   "examples": [
     {"input": "nums = [1,1,1,2,2,3], k = 2", "output": "[1,2]", "explain": None},
     {"input": "nums = [1], k = 1", "output": "[1]", "explain": None},
   ],
   "constraints": ["1 <= nums.length <= 10^5", "-10^4 <= nums[i] <= 10^4",
                   "k is in the range [1, number of distinct elements]",
                   "The answer is guaranteed to be unique"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public int[] topKFrequent(int[] nums, int k) {\n        \n    }\n}",
   "python": "class Solution:\n    def topKFrequent(self, nums: list[int], k: int) -> list[int]:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "topKFrequent",
   "args": ["nums", "k"], "arg_types": {"nums": "int[]", "k": "int"},
   "compare": "unordered", "timeout": {"java": 10, "python": 10},
 },
 "tests": [
   {"in": {"nums": [1, 1, 1, 2, 2, 3], "k": 2}, "out": [1, 2], "visible": True},
   {"in": {"nums": [1], "k": 1}, "out": [1], "visible": True},
   {"in": {"nums": [4, 4, 4, 4], "k": 1}, "out": [4]},
   {"in": {"nums": [1, 2, 3, 4, 5], "k": 5}, "out": [1, 2, 3, 4, 5]},
   {"in": {"nums": [-1, -1, -1, 2, 2, 5], "k": 2}, "out": [-1, 2]},
   {"in": {"nums": [3, 0, 1, 0], "k": 1}, "out": [0]},
   {"in": {"nums": [1] * 40000 + [2] * 30000 + [3] * 20000 + list(range(10, 10000)),
           "k": 3}, "out": [1, 2, 3]},
 ],
 "hints": [
   "Two steps hide in this problem: tally the counts, then select the top k from the tally. "
   "The tally is a hash map. The selection is where the interesting choice is.",
   "A min-heap of size k gives O(n log k) — you keep only the best k seen so far. But "
   "there is a sharper trick available because the counts are bounded.",
   "Bucket sort: a count can be at most nums.length, so make buckets[0..n] where "
   "buckets[c] lists the values occurring exactly c times. Walk the buckets from high to "
   "low, collecting until you have k. That is O(n) time and needs no comparison sort.",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "bucket-count",
 "viz_input": {"nums": [1, 1, 1, 2, 2, 3], "k": 2},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int[] topKFrequent(int[] nums, int k) {
        Map<Integer, Integer> count = new HashMap<>();
        for (int n : nums) count.merge(n, 1, Integer::sum);

        List<Integer>[] buckets = new List[nums.length + 1];
        for (Map.Entry<Integer, Integer> e : count.entrySet()) {
            int c = e.getValue();
            if (buckets[c] == null) buckets[c] = new ArrayList<>();
            buckets[c].add(e.getKey());
        }

        int[] out = new int[k];
        int idx = 0;
        for (int c = buckets.length - 1; c >= 1 && idx < k; c--) {
            if (buckets[c] == null) continue;
            for (int v : buckets[c]) {
                out[idx++] = v;
                if (idx == k) break;
            }
        }
        return out;
    }
}""",
   "python": """class Solution:
    def topKFrequent(self, nums, k):
        count = {}
        for n in nums:
            count[n] = count.get(n, 0) + 1
        buckets = [[] for _ in range(len(nums) + 1)]
        for v, c in count.items():
            buckets[c].append(v)
        out = []
        for c in range(len(buckets) - 1, 0, -1):
            for v in buckets[c]:
                out.append(v)
                if len(out) == k:
                    return out
        return out""",
 },
 "wrong": {
   "note": "Returns the k most frequent by insertion order rather than by count — passes "
           "the tiny examples where they coincide, fails once they diverge.",
   "java": """import java.util.*;

class Solution {
    public int[] topKFrequent(int[] nums, int k) {
        LinkedHashMap<Integer, Integer> count = new LinkedHashMap<>();
        for (int n : nums) count.merge(n, 1, Integer::sum);
        int[] out = new int[k];
        int i = 0;
        for (int key : count.keySet()) {
            if (i == k) break;
            out[i++] = key;
        }
        return out;
    }
}""",
 },
},
]

if __name__ == "__main__":
    apply(1, MISSIONS)
