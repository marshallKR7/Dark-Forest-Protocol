#!/usr/bin/env python3.13
"""Chapter 2 — CONVERGING FLEETS, all 5 missions."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply

MISSIONS = [

# ------------------------------------------------------------------ 1
{
 "id": "valid-palindrome",
 "story": {
   "title": "The Symmetric Signature",
   "brief": "<p>Fleet tracking. Two objects, decelerating hard, one inbound from each side of "
            "the Oort cloud.</p>"
            "<p>Each broadcasts an identification string. The PDC's authentication scheme is "
            "crude but effective: a genuine fleet signature reads the same forwards and "
            "backwards, once you discard punctuation and ignore case. Anything else is "
            "spoofed.</p>"
            "<p>You could reverse the string and compare. You could also just start at both "
            "ends and walk inward, which costs no extra memory at all.</p>",
   "directive": "Ignore non-alphanumerics, fold case, and confirm the signature is symmetric.",
   "reward": "Both signatures authenticate. They are genuine — and they are identical to each "
             "other, which is not supposed to be possible. Two objects, one identity."
 },
 "spec": {
   "statement": "<p>A phrase is a <strong>palindrome</strong> if, after converting all "
                "uppercase letters to lowercase and removing all non-alphanumeric "
                "characters, it reads the same forwards and backwards.</p>"
                "<p>Given a string <code>s</code>, return <code>true</code> if it is a "
                "palindrome, or <code>false</code> otherwise.</p>",
   "examples": [
     {"input": 's = "A man, a plan, a canal: Panama"', "output": "true",
      "explain": '"amanaplanacanalpanama" reads the same both ways.'},
     {"input": 's = "race a car"', "output": "false",
      "explain": '"raceacar" is not a palindrome.'},
     {"input": 's = " "', "output": "true",
      "explain": "After filtering, the string is empty — and an empty string is a palindrome."},
   ],
   "constraints": ["1 <= s.length <= 2 * 10^5",
                   "s consists of printable ASCII characters"],
 },
 "starters": {
   "java": "class Solution {\n    public boolean isPalindrome(String s) {\n        \n    }\n}",
   "python": "class Solution:\n    def isPalindrome(self, s: str) -> bool:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "isPalindrome",
   "args": ["s"], "arg_types": {"s": "string"},
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"s": "A man, a plan, a canal: Panama"}, "out": True, "visible": True},
   {"in": {"s": "race a car"}, "out": False, "visible": True},
   {"in": {"s": " "}, "out": True, "visible": True},
   {"in": {"s": "a"}, "out": True},
   {"in": {"s": ".,"}, "out": True},
   {"in": {"s": "0P"}, "out": False},
   {"in": {"s": "ab_a"}, "out": True},
   {"in": {"s": "Was it a car or a cat I saw?"}, "out": True},
   {"in": {"s": ("ab" * 50000) + ("ba" * 50000)}, "out": True},
 ],
 "hints": [
   "Building a cleaned copy of the string works and is perfectly readable. But you can "
   "answer the question without allocating anything — what does that suggest about where "
   "to stand?",
   "Put one index at each end. Skip forward over anything non-alphanumeric on the left, "
   "backward on the right, then compare the two characters you land on.",
   "while (l < r): advance l while s[l] is not alphanumeric; retreat r while s[r] is not "
   "alphanumeric; compare lowercase s[l] against lowercase s[r] and return false on a "
   "mismatch; then l++, r--. O(n) time and O(1) space. Watch the '0P' case — digits and "
   "letters are both alphanumeric, so case folding must not accidentally make '0' equal 'P'.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "two-pointer",
 "viz_input": {"s": "amanaplanacanalpanama"},
 "reference": {
   "java": """class Solution {
    public boolean isPalindrome(String s) {
        int l = 0, r = s.length() - 1;
        while (l < r) {
            while (l < r && !Character.isLetterOrDigit(s.charAt(l))) l++;
            while (l < r && !Character.isLetterOrDigit(s.charAt(r))) r--;
            if (Character.toLowerCase(s.charAt(l)) != Character.toLowerCase(s.charAt(r)))
                return false;
            l++;
            r--;
        }
        return true;
    }
}""",
   "python": """class Solution:
    def isPalindrome(self, s):
        l, r = 0, len(s) - 1
        while l < r:
            while l < r and not s[l].isalnum():
                l += 1
            while l < r and not s[r].isalnum():
                r -= 1
            if s[l].lower() != s[r].lower():
                return False
            l += 1
            r -= 1
        return True""",
 },
 "wrong": {
   "note": "Case-folds with a blind +32/-32 style comparison that treats '0' and 'P' as "
           "equal, so \"0P\" wrongly passes.",
   "java": """class Solution {
    public boolean isPalindrome(String s) {
        int l = 0, r = s.length() - 1;
        while (l < r) {
            while (l < r && !Character.isLetterOrDigit(s.charAt(l))) l++;
            while (l < r && !Character.isLetterOrDigit(s.charAt(r))) r--;
            char a = s.charAt(l), b = s.charAt(r);
            if (a != b && Math.abs(a - b) != 32) return false;
            l++;
            r--;
        }
        return true;
    }
}""",
 },
},

# ------------------------------------------------------------------ 2
{
 "id": "two-sum-ii-input-array-is-sorted",
 "story": {
   "title": "Closing Velocities",
   "brief": "<p>The two objects are decelerating on a schedule, and tracking has the whole "
            "profile: a list of closing velocities, already <strong>sorted ascending</strong>.</p>"
            "<p>Somewhere in that profile are two readings whose velocities sum to the exact "
            "rendezvous figure — the moment the fleets will meet.</p>"
            "<p>You solved this shape in Chapter 1 with a hash map. That still works. But the "
            "array is sorted now, and sorted means you can throw away half the search space "
            "with every comparison — using no extra memory at all.</p>",
   "directive": "Find the two 1-indexed positions summing to the target. O(1) extra space.",
   "reward": "Rendezvous at readings 427 and 1,904. The fleets meet in eleven days, four "
             "hundred AU out. Neither of them is slowing down enough to stop."
 },
 "spec": {
   "statement": "<p>Given a <strong>1-indexed</strong> array of integers "
                "<code>numbers</code> that is already sorted in non-decreasing order, find "
                "two numbers that add up to <code>target</code>.</p>"
                "<p>Return the two indices <code>[index1, index2]</code> with "
                "<code>1 &lt;= index1 &lt; index2</code>. There is exactly one solution, you "
                "may not use the same element twice, and your solution must use only "
                "<strong>constant extra space</strong>.</p>",
   "examples": [
     {"input": "numbers = [2,7,11,15], target = 9", "output": "[1,2]",
      "explain": "2 + 7 = 9, at 1-indexed positions 1 and 2."},
     {"input": "numbers = [2,3,4], target = 6", "output": "[1,3]", "explain": None},
     {"input": "numbers = [-1,0], target = -1", "output": "[1,2]", "explain": None},
   ],
   "constraints": ["2 <= numbers.length <= 3 * 10^4",
                   "-1000 <= numbers[i] <= 1000",
                   "numbers is sorted in non-decreasing order",
                   "Exactly one solution exists"],
 },
 "starters": {
   "java": "class Solution {\n    public int[] twoSum(int[] numbers, int target) {\n        \n    }\n}",
   "python": "class Solution:\n    def twoSum(self, numbers: list[int], target: int) -> list[int]:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "twoSum",
   "args": ["numbers", "target"], "arg_types": {"numbers": "int[]", "target": "int"},
   "compare": "exact", "timeout": {"java": 8, "python": 8},
   "time_limit_ms": {"java": 20, "python": 1500},
 },
 "tests": [
   {"in": {"numbers": [2, 7, 11, 15], "target": 9}, "out": [1, 2], "visible": True},
   {"in": {"numbers": [2, 3, 4], "target": 6}, "out": [1, 3], "visible": True},
   {"in": {"numbers": [-1, 0], "target": -1}, "out": [1, 2], "visible": True},
   {"in": {"numbers": [1, 2, 3, 4, 4, 9, 56, 90], "target": 8}, "out": [4, 5]},
   {"in": {"numbers": [-1000, -998, 0, 1, 998], "target": 0}, "out": [2, 5]},
   {"in": {"numbers": [0, 0], "target": 0}, "out": [1, 2]},
   {"in": {"numbers": list(range(-15000, 15000)), "target": 29997},
    "out": [29999, 30000]},
 ],
 "hints": [
   "The array is sorted. That is the whole gift — a hash map ignores it, and the problem "
   "explicitly bans the extra space a hash map needs.",
   "Stand at both ends. If the pair sums too low, the only way to increase it is to move "
   "the left pointer right. If too high, move the right pointer left.",
   "l=0, r=n-1. Compute numbers[l] + numbers[r]. Equal to target → return [l+1, r+1] "
   "(remember: 1-indexed). Less than target → l++. Greater → r--. Each step permanently "
   "eliminates one element, so it terminates in O(n) with O(1) space.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "two-pointer",
 "viz_input": {"nums": [2, 7, 11, 15], "target": 9},
 "reference": {
   "java": """class Solution {
    public int[] twoSum(int[] numbers, int target) {
        int l = 0, r = numbers.length - 1;
        while (l < r) {
            int sum = numbers[l] + numbers[r];
            if (sum == target) return new int[]{l + 1, r + 1};
            if (sum < target) l++;
            else r--;
        }
        return new int[0];
    }
}""",
   "python": """class Solution:
    def twoSum(self, numbers, target):
        l, r = 0, len(numbers) - 1
        while l < r:
            total = numbers[l] + numbers[r]
            if total == target:
                return [l + 1, r + 1]
            if total < target:
                l += 1
            else:
                r -= 1
        return []""",
 },
 "slow": {
   "note": 'Correct O(n^2) pair search that ignores the sorted order.',
   "java": """class Solution {
    public int[] twoSum(int[] numbers, int target) {
        for (int i = 0; i < numbers.length; i++)
            for (int j = i + 1; j < numbers.length; j++)
                if (numbers[i] + numbers[j] == target) return new int[]{i + 1, j + 1};
        return new int[0];
    }
}""",
 },
 "wrong": {
   "note": "Returns 0-indexed positions, ignoring the problem's 1-indexed requirement.",
   "java": """class Solution {
    public int[] twoSum(int[] numbers, int target) {
        int l = 0, r = numbers.length - 1;
        while (l < r) {
            int sum = numbers[l] + numbers[r];
            if (sum == target) return new int[]{l, r};
            if (sum < target) l++;
            else r--;
        }
        return new int[0];
    }
}""",
 },
},

# ------------------------------------------------------------------ 3
{
 "id": "3sum",
 "story": {
   "title": "The Third Body",
   "brief": "<p>Two objects were wrong. There are three.</p>"
            "<p>The third was hidden inside the combined gravitational signature of the "
            "other two — and it is only detectable because three bodies whose momentum "
            "vectors sum to zero form a closed system. That is what you are looking for in "
            "the tracking data: every triple that sums to zero.</p>"
            "<p>Distinct triples only. The same three bodies found in a different order are "
            "not a discovery, and duplicate readings must not produce duplicate answers.</p>",
   "directive": "Return every distinct triple summing to zero. No repeats.",
   "reward": "Four closed triples. Four. Which means there are not three objects out there "
             "and there are not four — there are twelve, flying in formation, and they have "
             "been arranging themselves so that only their sums are visible."
 },
 "spec": {
   "statement": "<p>Given an integer array <code>nums</code>, return all the triplets "
                "<code>[nums[i], nums[j], nums[k]]</code> such that "
                "<code>i != j</code>, <code>i != k</code>, <code>j != k</code>, and "
                "<code>nums[i] + nums[j] + nums[k] == 0</code>.</p>"
                "<p>The solution set must <strong>not contain duplicate triplets</strong>. "
                "You may return the triplets, and the values within them, in any order.</p>",
   "examples": [
     {"input": "nums = [-1,0,1,2,-1,-4]", "output": "[[-1,-1,2],[-1,0,1]]",
      "explain": "Two distinct triples. The repeated -1 must not create a repeated triple."},
     {"input": "nums = [0,1,1]", "output": "[]",
      "explain": "No triple sums to zero."},
     {"input": "nums = [0,0,0]", "output": "[[0,0,0]]",
      "explain": "Exactly one triple, reported once."},
   ],
   "constraints": ["3 <= nums.length <= 3000", "-10^5 <= nums[i] <= 10^5"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<List<Integer>> threeSum(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def threeSum(self, nums: list[int]) -> list[list[int]]:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "threeSum",
   "args": ["nums"], "arg_types": {"nums": "int[]"},
   "compare": "unordered_deep", "timeout": {"java": 12, "python": 12},
   "time_limit_ms": {"java": 200, "python": 1500},
 },
 "tests": [
   {"in": {"nums": [-1, 0, 1, 2, -1, -4]}, "out": [[-1, -1, 2], [-1, 0, 1]], "visible": True},
   {"in": {"nums": [0, 1, 1]}, "out": [], "visible": True},
   {"in": {"nums": [0, 0, 0]}, "out": [[0, 0, 0]], "visible": True},
   {"in": {"nums": [0, 0, 0, 0]}, "out": [[0, 0, 0]]},
   {"in": {"nums": [-2, 0, 1, 1, 2]}, "out": [[-2, 0, 2], [-2, 1, 1]]},
   {"in": {"nums": [1, 2, -2, -1]}, "out": []},
   {"in": {"nums": [-4, -2, -2, -2, 0, 1, 2, 2, 2, 3, 3, 4, 4, 6, 6]},
    "out": [[-4, -2, 6], [-4, 0, 4], [-4, 1, 3], [-4, 2, 2],
            [-2, -2, 4], [-2, 0, 2]]},
   # Stress: many duplicates, which is where a naive dedup blows up.
   {"in": {"nums": [0] * 1500 + [1] * 750 + [-1] * 750},
    "out": [[-1, 0, 1], [0, 0, 0]]},
 ],
 "hints": [
   "Fix one element and the problem collapses to Two Sum on the rest — and you already know "
   "the O(n) sorted way to do Two Sum.",
   "Sort the array first. Then for each index i, run a two-pointer sweep over the range to "
   "its right looking for the pair that sums to -nums[i].",
   "After sorting: for each i, skip it if nums[i] == nums[i-1] (that outer value is already "
   "done). Then l=i+1, r=n-1; on a hit, record the triple and advance BOTH pointers past "
   "their duplicates. Sorting is what makes dedup a local comparison instead of a set of "
   "triples. Breaking out early when nums[i] > 0 is a free speed-up. O(n^2) overall.",
 ],
 "complexity": {"time": "O(n^2)", "space": "O(1)"},
 "viz": "two-pointer", "viz_input": {"mode": "threesum", "nums": [-1, 0, 1, 2, -1, -4]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> threeSum(int[] nums) {
        Arrays.sort(nums);
        List<List<Integer>> out = new ArrayList<>();
        for (int i = 0; i < nums.length - 2; i++) {
            if (nums[i] > 0) break;
            if (i > 0 && nums[i] == nums[i - 1]) continue;
            int l = i + 1, r = nums.length - 1;
            while (l < r) {
                int sum = nums[i] + nums[l] + nums[r];
                if (sum < 0) l++;
                else if (sum > 0) r--;
                else {
                    out.add(Arrays.asList(nums[i], nums[l], nums[r]));
                    while (l < r && nums[l] == nums[l + 1]) l++;
                    while (l < r && nums[r] == nums[r - 1]) r--;
                    l++;
                    r--;
                }
            }
        }
        return out;
    }
}""",
   "python": """class Solution:
    def threeSum(self, nums):
        nums.sort()
        out = []
        for i in range(len(nums) - 2):
            if nums[i] > 0:
                break
            if i > 0 and nums[i] == nums[i - 1]:
                continue
            l, r = i + 1, len(nums) - 1
            while l < r:
                total = nums[i] + nums[l] + nums[r]
                if total < 0:
                    l += 1
                elif total > 0:
                    r -= 1
                else:
                    out.append([nums[i], nums[l], nums[r]])
                    while l < r and nums[l] == nums[l + 1]:
                        l += 1
                    while l < r and nums[r] == nums[r - 1]:
                        r -= 1
                    l += 1
                    r -= 1
        return out""",
 },
 "slow": {
   "note": 'Correct O(n^3) triple loop with a set for de-duplication.',
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> threeSum(int[] nums) {
        Arrays.sort(nums);
        Set<List<Integer>> seen = new HashSet<>();
        int n = nums.length;
        for (int i = 0; i < n; i++)
            for (int j = i + 1; j < n; j++)
                for (int k = j + 1; k < n; k++)
                    if (nums[i] + nums[j] + nums[k] == 0)
                        seen.add(Arrays.asList(nums[i], nums[j], nums[k]));
        return new ArrayList<>(seen);
    }
}""",
 },
 "wrong": {
   "note": "Skips the inner duplicate advance, so [0,0,0,0] reports [0,0,0] twice.",
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> threeSum(int[] nums) {
        Arrays.sort(nums);
        List<List<Integer>> out = new ArrayList<>();
        for (int i = 0; i < nums.length - 2; i++) {
            if (i > 0 && nums[i] == nums[i - 1]) continue;
            int l = i + 1, r = nums.length - 1;
            while (l < r) {
                int sum = nums[i] + nums[l] + nums[r];
                if (sum < 0) l++;
                else if (sum > 0) r--;
                else {
                    out.add(Arrays.asList(nums[i], nums[l], nums[r]));
                    l++;
                    r--;
                }
            }
        }
        return out;
    }
}""",
 },
},

# ------------------------------------------------------------------ 4
{
 "id": "container-with-most-water",
 "story": {
   "title": "The Widest Sail",
   "brief": "<p>Twelve objects in formation, and now you know what they are: a radiation "
            "sail under construction, assembled in vacuum.</p>"
            "<p>The tracking data gives you the height of every strut. A sail is spanned "
            "between two struts, and the radiation it can catch is its <em>width</em> — the "
            "distance between them — times its usable <em>height</em>, which is the shorter "
            "of the two. A tall strut paired with a short one wastes everything above the "
            "short one.</p>"
            "<p>Find the maximum area they can span. Trying every pair is O(n²) and there "
            "are a hundred thousand struts.</p>",
   "directive": "Return the maximum water area between two lines.",
   "reward": "Maximum span: forty-nine thousand square metres of sail. At that area, under "
             "our sun's output, the acceleration curve puts them in Earth orbit in four "
             "hundred years. They are not visiting. They are arriving."
 },
 "spec": {
   "statement": "<p>You are given an integer array <code>height</code> of length "
                "<code>n</code>. There are <code>n</code> vertical lines, where line "
                "<code>i</code> runs from <code>(i, 0)</code> to <code>(i, height[i])</code>.</p>"
                "<p>Find two lines that together with the x-axis form a container holding "
                "the most water, and return that maximum amount. You may not slant the "
                "container.</p>",
   "examples": [
     {"input": "height = [1,8,6,2,5,4,8,3,7]", "output": "49",
      "explain": "Lines at index 1 and 8: width 7, usable height min(8,7)=7 → 49."},
     {"input": "height = [1,1]", "output": "1", "explain": None},
   ],
   "constraints": ["n == height.length", "2 <= n <= 10^5", "0 <= height[i] <= 10^4"],
 },
 "starters": {
   "java": "class Solution {\n    public int maxArea(int[] height) {\n        \n    }\n}",
   "python": "class Solution:\n    def maxArea(self, height: list[int]) -> int:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "maxArea",
   "args": ["height"], "arg_types": {"height": "int[]"},
   "compare": "exact", "timeout": {"java": 10, "python": 10},
   "time_limit_ms": {"java": 100, "python": 1500},
 },
 "tests": [
   {"in": {"height": [1, 8, 6, 2, 5, 4, 8, 3, 7]}, "out": 49, "visible": True},
   {"in": {"height": [1, 1]}, "out": 1, "visible": True},
   {"in": {"height": [4, 3, 2, 1, 4]}, "out": 16},
   {"in": {"height": [1, 2, 1]}, "out": 2},
   {"in": {"height": [0, 0]}, "out": 0},
   {"in": {"height": [2, 3, 4, 5, 18, 17, 6]}, "out": 17},
   {"in": {"height": [10000] * 2 + [0] * 50000 + [10000] * 2}, "out": 500030000},
   # Stress: 100k struts. Every-pair is 5e9 comparisons.
   {"in": {"height": [i % 9973 for i in range(100000)]}, "out": 895056804},
 ],
 "hints": [
   "Area is width × the shorter of the two heights. Start with the widest possible "
   "container — that maximises the width term, and every other container is narrower.",
   "With pointers at both ends, you must move one inward, which always loses width. So the "
   "only way to possibly gain is to improve the limiting height — move the shorter line.",
   "l=0, r=n-1, best=0. Each step: best = max(best, (r-l) * min(h[l], h[r])), then move "
   "whichever pointer has the smaller height. Moving the taller one can never help: the "
   "shorter line still caps the height while the width has shrunk. That argument is the "
   "answer to 'why is this correct', which is what an interviewer will actually ask.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "two-pointer", "viz_input": {"mode": "container", "height": [1, 8, 6, 2, 5, 4, 8, 3, 7]},
 "reference": {
   "java": """class Solution {
    public int maxArea(int[] height) {
        int l = 0, r = height.length - 1, best = 0;
        while (l < r) {
            best = Math.max(best, (r - l) * Math.min(height[l], height[r]));
            if (height[l] < height[r]) l++;
            else r--;
        }
        return best;
    }
}""",
   "python": """class Solution:
    def maxArea(self, height):
        l, r, best = 0, len(height) - 1, 0
        while l < r:
            best = max(best, (r - l) * min(height[l], height[r]))
            if height[l] < height[r]:
                l += 1
            else:
                r -= 1
        return best""",
 },
 "slow": {
   "note": 'Correct O(n^2): tries every pair of lines.',
   "java": """class Solution {
    public int maxArea(int[] height) {
        int best = 0;
        for (int i = 0; i < height.length; i++)
            for (int j = i + 1; j < height.length; j++)
                best = Math.max(best, (j - i) * Math.min(height[i], height[j]));
        return best;
    }
}""",
 },
 "wrong": {
   "note": "Moves the taller pointer, which discards width without ever raising the "
           "limiting height — [4,3,2,1,4] returns 4 instead of 16.",
   "java": """class Solution {
    public int maxArea(int[] height) {
        int l = 0, r = height.length - 1, best = 0;
        while (l < r) {
            best = Math.max(best, (r - l) * Math.min(height[l], height[r]));
            if (height[l] > height[r]) l++;
            else r--;
        }
        return best;
    }
}""",
 },
},

# ------------------------------------------------------------------ 5
{
 "id": "trapping-rain-water",
 "story": {
   "title": "What the Hull Holds",
   "brief": "<p>The sail is a decoy. Behind it, the real hull profile has finally resolved — "
            "and it is not smooth. It is a ridge line of peaks and troughs.</p>"
            "<p>Every trough between two higher peaks will hold coolant. The total volume "
            "tells you the ship's thermal capacity, and thermal capacity tells you crew "
            "count.</p>"
            "<p>Column by column: the water above any column is bounded by the tallest peak "
            "to its left and the tallest to its right — whichever is shorter — minus the "
            "column's own height. Every naive version of this recomputes those maxima. "
            "Don't.</p>",
   "directive": "Return the total trapped volume. O(n) time, O(1) space.",
   "reward": "Thermal capacity implies a crew of roughly one thousand. One thousand of them, "
             "four hundred years out, decelerating into our system behind a sail the size of "
             "a country. And the Trisolaran fleet is supposed to be four hundred and fifteen "
             "years away. Somebody sent an advance party."
 },
 "spec": {
   "statement": "<p>Given <code>n</code> non-negative integers representing an elevation "
                "map where the width of each bar is <code>1</code>, compute how much water "
                "it can trap after raining.</p>",
   "examples": [
     {"input": "height = [0,1,0,2,1,0,1,3,2,1,2,1]", "output": "6",
      "explain": "Six units of water are trapped across the troughs."},
     {"input": "height = [4,2,0,3,2,5]", "output": "9", "explain": None},
   ],
   "constraints": ["n == height.length", "1 <= n <= 2 * 10^4",
                   "0 <= height[i] <= 10^5"],
 },
 "starters": {
   "java": "class Solution {\n    public int trap(int[] height) {\n        \n    }\n}",
   "python": "class Solution:\n    def trap(self, height: list[int]) -> int:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "trap",
   "args": ["height"], "arg_types": {"height": "int[]"},
   "compare": "exact", "timeout": {"java": 10, "python": 10},
   "time_limit_ms": {"java": 25, "python": 1500},
 },
 "tests": [
   {"in": {"height": [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]}, "out": 6, "visible": True},
   {"in": {"height": [4, 2, 0, 3, 2, 5]}, "out": 9, "visible": True},
   {"in": {"height": [1]}, "out": 0},
   {"in": {"height": [2, 0, 2]}, "out": 2},
   {"in": {"height": [3, 2, 1]}, "out": 0},
   {"in": {"height": [0, 0, 0]}, "out": 0},
   {"in": {"height": [5, 4, 1, 2]}, "out": 1},
   {"in": {"height": [100000, 0, 100000]}, "out": 100000},
   {"in": {"height": ([0, 20000] * 10000)}, "out": 199980000},
 ],
 "hints": [
   "Think per column, not per trough. Water above column i is "
   "min(maxLeft[i], maxRight[i]) - height[i], clamped at zero.",
   "That formula gives an easy O(n) time / O(n) space solution: precompute the two prefix-"
   "maximum arrays. To reach O(1) space, notice you only ever need the *shorter* of the two "
   "maxima — so you only need to be certain about one side at a time.",
   "Two pointers with running maxima. l=0, r=n-1, leftMax=0, rightMax=0. If "
   "height[l] < height[r], then leftMax is definitely the binding constraint for column l: "
   "update leftMax and add leftMax - height[l]. Otherwise do the mirror on the right. The "
   "comparison guarantees the side you process is the shorter one, so the other side's "
   "unknown maximum cannot matter.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "two-pointer", "viz_input": {"mode": "rain", "height": [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]},
 "reference": {
   "java": """class Solution {
    public int trap(int[] height) {
        int l = 0, r = height.length - 1;
        int leftMax = 0, rightMax = 0, total = 0;
        while (l < r) {
            if (height[l] < height[r]) {
                leftMax = Math.max(leftMax, height[l]);
                total += leftMax - height[l];
                l++;
            } else {
                rightMax = Math.max(rightMax, height[r]);
                total += rightMax - height[r];
                r--;
            }
        }
        return total;
    }
}""",
   "python": """class Solution:
    def trap(self, height):
        l, r = 0, len(height) - 1
        left_max = right_max = total = 0
        while l < r:
            if height[l] < height[r]:
                left_max = max(left_max, height[l])
                total += left_max - height[l]
                l += 1
            else:
                right_max = max(right_max, height[r])
                total += right_max - height[r]
                r -= 1
        return total""",
 },
 "slow": {
   "note": 'Correct O(n^2): rescans left and right maxima for every column.',
   "java": """class Solution {
    public int trap(int[] h) {
        int total = 0;
        for (int i = 0; i < h.length; i++) {
            int l = 0, r = 0;
            for (int j = 0; j <= i; j++) l = Math.max(l, h[j]);
            for (int j = i; j < h.length; j++) r = Math.max(r, h[j]);
            total += Math.min(l, r) - h[i];
        }
        return total;
    }
}""",
 },
 "wrong": {
   "note": "Uses the global maximum as the bound for every column instead of the per-side "
           "maxima, so [4,2,0,3,2,5] returns 14 instead of 9.",
   "java": """class Solution {
    public int trap(int[] height) {
        if (height.length == 0) return 0;
        int max = 0;
        for (int h : height) max = Math.max(max, h);
        int total = 0;
        for (int i = 1; i < height.length - 1; i++) total += max - height[i];
        return total;
    }
}""",
 },
},
]

CINEMATIC = {
 "codename": "CONVERGING FLEETS",
 "title": "End of Chapter Two",
 "text": "Fleet tracking has filed its report and been reassigned.\n\n"
         "Twelve objects, flying as one. A radiation sail spanning forty-nine thousand square "
         "metres. A hull profile with the thermal capacity for a thousand crew. Decelerating "
         "on a curve that ends in Earth orbit.\n\n"
         "Four hundred years out.\n\n"
         "The Trisolaran main fleet is four hundred and fifteen years away. This is not it. "
         "This is something that left earlier, travelling faster, and arriving first — and "
         "the identification signatures of the two lead objects were byte-identical, which "
         "means they are not broadcasting who they are. They are broadcasting what they were "
         "told to say.\n\n"
         "There is one more thing in the data, and it is why you are being moved again.\n\n"
         "Eleven minutes ago, something in the formation began to unfold. Not deploy — "
         "unfold, the way a thing folded through more dimensions than three comes apart into "
         "them. It is shedding dimensions as it comes, and each one it loses makes it "
         "smaller, faster, and harder to see.\n\n"
         "There is a window, while it is still large enough to intercept.\n\n"
         "Find it."
}

if __name__ == "__main__":
    apply(2, MISSIONS, cinematic=CINEMATIC)
