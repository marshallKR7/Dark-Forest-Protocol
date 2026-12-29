#!/usr/bin/env python3.13
"""Chapter 1 — RED COAST ECHO, missions 6-9 plus the closing cinematic."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply

MISSIONS = [

# ------------------------------------------------------------------ 6
{
 "id": "encode-and-decode-strings",
 "story": {
   "title": "Build the Channel",
   "brief": "<p>You have been reading someone else's protocol for a week. Now you need your "
            "own.</p>"
            "<p>The uplink accepts exactly one string. You have a list of them, and the "
            "list must survive the round trip intact — every element, in order, including "
            "the empty ones, including any that happen to contain your delimiter.</p>"
            "<p>That last clause is the whole problem. Any separator you pick can appear "
            "inside the payload. Pick a scheme where that cannot hurt you.</p>",
   "directive": "Encode the list to one string, and decode it back to exactly the original list.",
   "reward": "Channel open. Length-prefixed, delimiter-proof, and it round-trips the eleven "
             "archived messages byte for byte. You can now send as well as listen. "
             "Somebody should probably decide whether that is wise."
 },
 "spec": {
   "statement": "<p>Design an algorithm to encode a list of strings into a single string, "
                "and another to decode that string back into the original list.</p>"
                "<p>Implement <code>encode(List&lt;String&gt;) -&gt; String</code> and "
                "<code>decode(String) -&gt; List&lt;String&gt;</code>. Your two methods "
                "only have to agree with each other — any encoding is accepted so long as "
                "<code>decode(encode(x))</code> returns <code>x</code>.</p>"
                "<p>Strings may contain <strong>any</strong> characters, including whatever "
                "you were hoping to use as a separator.</p>",
   "examples": [
     {"input": 'strs = ["neet","code","love","you"]',
      "output": '["neet","code","love","you"]',
      "explain": "Encoded to one string, then decoded back unchanged."},
     {"input": 'strs = ["we","say",":","yes"]', "output": '["we","say",":","yes"]',
      "explain": "A payload containing ':' must not break the scheme."},
   ],
   "constraints": ["0 <= strs.length < 100", "0 <= strs[i].length < 200",
                   "strs[i] contains only UTF-8 characters"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n\n    public String encode(List<String> strs) {\n        \n    }\n\n    public List<String> decode(String str) {\n        \n    }\n}",
   "python": "class Solution:\n\n    def encode(self, strs: list[str]) -> str:\n        pass\n\n    def decode(self, s: str) -> list[str]:\n        pass",
 },
 "judge": {
   "kind": "roundtrip", "design_class": "Solution", "chain": ["encode", "decode"],
   "args": ["strs"], "arg_types": {"strs": "List<String>"},
   "compare": "custom:encode_decode_roundtrip", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"strs": ["neet", "code", "love", "you"]},
    "out": ["neet", "code", "love", "you"], "visible": True},
   {"in": {"strs": ["we", "say", ":", "yes"]},
    "out": ["we", "say", ":", "yes"], "visible": True},
   {"in": {"strs": []}, "out": []},
   {"in": {"strs": [""]}, "out": [""]},
   {"in": {"strs": ["", ""]}, "out": ["", ""]},
   {"in": {"strs": ["#", "##", "3#x"]}, "out": ["#", "##", "3#x"]},
   {"in": {"strs": ["12#34", "5", ""]}, "out": ["12#34", "5", ""]},
   {"in": {"strs": ["a" * 199, "b", "c" * 150]}, "out": ["a" * 199, "b", "c" * 150]},
 ],
 "hints": [
   "Any character you choose as a delimiter can legally appear in the data. So stop trying "
   "to find a safe character — change the shape of the encoding instead.",
   "If the decoder knows how many characters to read before it starts reading them, the "
   "contents cannot confuse it. Put the length in front of each string.",
   "Encode each string as length + '#' + string, e.g. ['ab','c'] -> '2#ab1#c'. To decode, "
   "scan to the first '#', parse the integer before it as n, take the next n characters "
   "verbatim, and continue from there. A '#' inside a payload is harmless because you never "
   "search past the length header.",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "hashing", "viz_input": {"mode": "codec", "strs": ["neet", "code", "", "4#you"]},
 "reference": {
   "java": """import java.util.*;

class Solution {

    public String encode(List<String> strs) {
        StringBuilder sb = new StringBuilder();
        for (String s : strs) sb.append(s.length()).append('#').append(s);
        return sb.toString();
    }

    public List<String> decode(String str) {
        List<String> out = new ArrayList<>();
        int i = 0;
        while (i < str.length()) {
            int j = str.indexOf('#', i);
            int len = Integer.parseInt(str.substring(i, j));
            out.add(str.substring(j + 1, j + 1 + len));
            i = j + 1 + len;
        }
        return out;
    }
}""",
   "python": """class Solution:

    def encode(self, strs):
        return "".join(f"{len(s)}#{s}" for s in strs)

    def decode(self, s):
        out, i = [], 0
        while i < len(s):
            j = s.index("#", i)
            n = int(s[i:j])
            out.append(s[j + 1:j + 1 + n])
            i = j + 1 + n
        return out""",
 },
 "wrong": {
   "note": "Joins on a delimiter, so any payload containing that delimiter splits apart — "
           "and a trailing empty string vanishes.",
   "java": """import java.util.*;

class Solution {

    public String encode(List<String> strs) {
        return String.join(":", strs);
    }

    public List<String> decode(String str) {
        return new ArrayList<>(Arrays.asList(str.split(":")));
    }
}""",
 },
},

# ------------------------------------------------------------------ 7
{
 "id": "product-of-array-except-self",
 "story": {
   "title": "Calibration Without the Sun",
   "brief": "<p>The array holds the gain of every stage in the receiver chain, and the sun "
            "is one of those stages — the amplifier that made 1971 possible.</p>"
            "<p>For each stage you need the total gain of <em>every other</em> stage: what "
            "the chain would deliver with that one element removed. Do it for all of them.</p>"
            "<p>One stage logs a gain of zero. So the obvious approach — total product, "
            "divide by each element — dies on the first division. Engineering has also "
            "forbidden division outright; the fixed-point unit is a casualty of the "
            "blockade.</p>",
   "directive": "For each index, return the product of all other elements. No division.",
   "reward": "Calibration holds. And with the sun's own gain factored out, the 1971 signal is "
             "far weaker than the archive claims — barely above the noise floor. It should "
             "never have been heard at all. Something on the other end was listening very, "
             "very carefully."
 },
 "spec": {
   "statement": "<p>Given an integer array <code>nums</code>, return an array "
                "<code>answer</code> such that <code>answer[i]</code> is the product of all "
                "elements of <code>nums</code> except <code>nums[i]</code>.</p>"
                "<p>You must write an algorithm that runs in <strong>O(n)</strong> time and "
                "<strong>without using the division operation</strong>. Every product is "
                "guaranteed to fit in a 32-bit integer.</p>",
   "examples": [
     {"input": "nums = [1,2,3,4]", "output": "[24,12,8,6]", "explain": None},
     {"input": "nums = [-1,1,0,-3,3]", "output": "[0,0,9,0,0]",
      "explain": "A zero in the input makes the division approach impossible."},
   ],
   "constraints": ["2 <= nums.length <= 10^5", "-30 <= nums[i] <= 30",
                   "The product of any prefix or suffix fits in a 32-bit integer"],
 },
 "starters": {
   "java": "class Solution {\n    public int[] productExceptSelf(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def productExceptSelf(self, nums: list[int]) -> list[int]:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "productExceptSelf",
   "args": ["nums"], "arg_types": {"nums": "int[]"},
   "compare": "exact", "timeout": {"java": 10, "python": 10},
   "time_limit_ms": {"java": 100, "python": 1500},
 },
 "tests": [
   {"in": {"nums": [1, 2, 3, 4]}, "out": [24, 12, 8, 6], "visible": True},
   {"in": {"nums": [-1, 1, 0, -3, 3]}, "out": [0, 0, 9, 0, 0], "visible": True},
   {"in": {"nums": [2, 3]}, "out": [3, 2]},
   {"in": {"nums": [0, 0]}, "out": [0, 0]},
   {"in": {"nums": [0, 5]}, "out": [5, 0]},
   {"in": {"nums": [-1, -1, -1]}, "out": [1, 1, 1]},
   {"in": {"nums": [1, 1, 1, 1, 1]}, "out": [1, 1, 1, 1, 1]},
   {"in": {"nums": [1] * 50000 + [2] + [1] * 49999}, "out": [2] * 50000 + [1] + [2] * 49999},
 ],
 "hints": [
   "The product of everything except index i splits cleanly into two independent pieces: "
   "everything strictly to the left of i, and everything strictly to the right.",
   "Both pieces are running products. Sweep left to right accumulating the prefix product, "
   "then right to left accumulating the suffix product, and multiply them together.",
   "Write the prefix products straight into the output array (answer[i] = product of "
   "nums[0..i-1], starting at 1). Then walk backwards with a single suffix variable, "
   "multiplying it into answer[i] before folding nums[i] into it. That is O(n) time and no "
   "extra arrays beyond the output.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "prefix-suffix",
 "viz_input": {"nums": [1, 2, 3, 4]},
 "reference": {
   "java": """class Solution {
    public int[] productExceptSelf(int[] nums) {
        int n = nums.length;
        int[] answer = new int[n];
        answer[0] = 1;
        for (int i = 1; i < n; i++) answer[i] = answer[i - 1] * nums[i - 1];
        int suffix = 1;
        for (int i = n - 1; i >= 0; i--) {
            answer[i] *= suffix;
            suffix *= nums[i];
        }
        return answer;
    }
}""",
   "python": """class Solution:
    def productExceptSelf(self, nums):
        n = len(nums)
        answer = [1] * n
        for i in range(1, n):
            answer[i] = answer[i - 1] * nums[i - 1]
        suffix = 1
        for i in range(n - 1, -1, -1):
            answer[i] *= suffix
            suffix *= nums[i]
        return answer""",
 },
 "slow": {
   "note": 'Correct O(n^2): recomputes every product from scratch.',
   "java": """class Solution {
    public int[] productExceptSelf(int[] nums) {
        int n = nums.length;
        int[] ans = new int[n];
        for (int i = 0; i < n; i++) {
            int p = 1;
            for (int j = 0; j < n; j++) if (j != i) p *= nums[j];
            ans[i] = p;
        }
        return ans;
    }
}""",
 },
 "wrong": {
   "note": "Uses total-product-divided-by-element, which throws on any zero and is banned "
           "by the problem anyway.",
   "java": """class Solution {
    public int[] productExceptSelf(int[] nums) {
        int total = 1;
        for (int n : nums) total *= n;
        int[] answer = new int[nums.length];
        for (int i = 0; i < nums.length; i++) answer[i] = total / nums[i];
        return answer;
    }
}""",
 },
},

# ------------------------------------------------------------------ 8
{
 "id": "valid-sudoku",
 "story": {
   "title": "The Lattice Checksum",
   "brief": "<p>The final intercept is not text. It is a nine-by-nine grid, partially "
            "filled, and the accompanying frame declares it a checksum.</p>"
            "<p>The rule is stated plainly in the frame: within any row, any column, or any "
            "of the nine three-by-three blocks, no symbol may repeat. Blanks are permitted "
            "— the grid does not have to be complete, only <em>consistent</em>.</p>"
            "<p>If it validates, the lattice is a genuine artefact of the sender's "
            "mathematics. If it does not, someone in this building forged it.</p>",
   "directive": "Validate the grid. Rows, columns, and 3x3 blocks — filled cells only.",
   "reward": "The lattice validates. Rows, columns, blocks — clean. This is real, and it is "
             "not a message: it is a proof. The sender is showing us they can count, and "
             "that they expect us to check."
 },
 "spec": {
   "statement": "<p>Determine if a <code>9 x 9</code> Sudoku board is <strong>valid</strong>. "
                "Only the filled cells need to be validated, according to three rules:</p>"
                "<ul>"
                "<li>Each row must contain the digits <code>1-9</code> without repetition.</li>"
                "<li>Each column must contain the digits <code>1-9</code> without repetition.</li>"
                "<li>Each of the nine <code>3 x 3</code> sub-boxes must contain the digits "
                "<code>1-9</code> without repetition.</li>"
                "</ul>"
                "<p>Empty cells are the character <code>'.'</code>. A partially filled board "
                "can be valid, and validity does <em>not</em> imply the board is solvable.</p>",
   "examples": [
     {"input": "board = [[\"5\",\"3\",\".\", ...]]  (see tests)", "output": "true",
      "explain": "No row, column or block repeats a digit."},
     {"input": "the same board with board[0][0] changed from \"5\" to \"8\"",
      "output": "false",
      "explain": "Two 8s now share the top-left 3x3 block."},
   ],
   "constraints": ["board.length == 9", "board[i].length == 9",
                   "board[i][j] is a digit 1-9 or '.'"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public boolean isValidSudoku(char[][] board) {\n        \n    }\n}",
   "python": "class Solution:\n    def isValidSudoku(self, board: list[list[str]]) -> bool:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "isValidSudoku",
   "args": ["board"], "arg_types": {"board": "char[][]"},
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"board": [
       ["5","3",".",".","7",".",".",".","."],
       ["6",".",".","1","9","5",".",".","."],
       [".","9","8",".",".",".",".","6","."],
       ["8",".",".",".","6",".",".",".","3"],
       ["4",".",".","8",".","3",".",".","1"],
       ["7",".",".",".","2",".",".",".","6"],
       [".","6",".",".",".",".","2","8","."],
       [".",".",".","4","1","9",".",".","5"],
       [".",".",".",".","8",".",".","7","9"]]},
    "out": True, "visible": True},
   {"in": {"board": [
       ["8","3",".",".","7",".",".",".","."],
       ["6",".",".","1","9","5",".",".","."],
       [".","9","8",".",".",".",".","6","."],
       ["8",".",".",".","6",".",".",".","3"],
       ["4",".",".","8",".","3",".",".","1"],
       ["7",".",".",".","2",".",".",".","6"],
       [".","6",".",".",".",".","2","8","."],
       [".",".",".","4","1","9",".",".","5"],
       [".",".",".",".","8",".",".","7","9"]]},
    "out": False, "visible": True},
   {"in": {"board": [["." for _ in range(9)] for _ in range(9)]}, "out": True},
   # Duplicate in a row only.
   {"in": {"board": [["1",".",".",".",".",".",".",".","1"]]
                    + [["." for _ in range(9)] for _ in range(8)]}, "out": False},
   # Duplicate in a column only.
   {"in": {"board": [["2"] + ["."] * 8] + [["."] * 9 for _ in range(7)]
                    + [["2"] + ["."] * 8]}, "out": False},
   # Duplicate inside one 3x3 block, but not in any row or column.
   {"in": {"board": [
       ["7",".","."],
       [".",".","."],
       [".",".","7"]] + [["." for _ in range(9)] for _ in range(6)]}, "out": False},
   # Full, legal board.
   {"in": {"board": [
       ["5","3","4","6","7","8","9","1","2"],
       ["6","7","2","1","9","5","3","4","8"],
       ["1","9","8","3","4","2","5","6","7"],
       ["8","5","9","7","6","1","4","2","3"],
       ["4","2","6","8","5","3","7","9","1"],
       ["7","1","3","9","2","4","8","5","6"],
       ["9","6","1","5","3","7","2","8","4"],
       ["2","8","7","4","1","9","6","3","5"],
       ["3","4","5","2","8","6","1","7","9"]]},
    "out": True},
 ],
 "hints": [
   "Three independent constraints over the same cells. You can check them in three passes, "
   "or all at once in a single pass — the single pass is cleaner than it sounds.",
   "Keep 9 row sets, 9 column sets and 9 block sets. The only trick is mapping a cell to "
   "its block index.",
   "Block index is (row / 3) * 3 + (col / 3) with integer division. Walk every cell once; "
   "skip '.'; for a digit, try to insert it into rowSet[r], colSet[c] and blockSet[b], and "
   "return false the moment any insert finds it already present.",
 ],
 "complexity": {"time": "O(1)", "space": "O(1)"},
 "viz": "hashing", "viz_input": {"mode": "sudoku", "board": [["8", "3", ".", ".", "7", ".", ".", ".", "."], ["6", ".", ".", "1", "9", "5", ".", ".", "."], [".", "9", "8", ".", ".", ".", ".", "6", "."], ["8", ".", ".", ".", "6", ".", ".", ".", "3"], ["4", ".", ".", "8", ".", "3", ".", ".", "1"], ["7", ".", ".", ".", "2", ".", ".", ".", "6"], [".", "6", ".", ".", ".", ".", "2", "8", "."], [".", ".", ".", "4", "1", "9", ".", ".", "5"], [".", ".", ".", ".", "8", ".", ".", "7", "9"]]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public boolean isValidSudoku(char[][] board) {
        Set<Character>[] rows = newSets(9), cols = newSets(9), blocks = newSets(9);
        for (int r = 0; r < board.length; r++) {
            for (int c = 0; c < board[r].length; c++) {
                char ch = board[r][c];
                if (ch == '.') continue;
                int b = (r / 3) * 3 + (c / 3);
                if (!rows[r].add(ch) || !cols[c].add(ch) || !blocks[b].add(ch)) return false;
            }
        }
        return true;
    }

    private Set<Character>[] newSets(int n) {
        Set<Character>[] s = new HashSet[n];
        for (int i = 0; i < n; i++) s[i] = new HashSet<>();
        return s;
    }
}""",
   "python": """class Solution:
    def isValidSudoku(self, board):
        rows = [set() for _ in range(9)]
        cols = [set() for _ in range(9)]
        blocks = [set() for _ in range(9)]
        for r, row in enumerate(board):
            for c, ch in enumerate(row):
                if ch == ".":
                    continue
                b = (r // 3) * 3 + (c // 3)
                if ch in rows[r] or ch in cols[c] or ch in blocks[b]:
                    return False
                rows[r].add(ch)
                cols[c].add(ch)
                blocks[b].add(ch)
        return True""",
 },
 "wrong": {
   "note": "Checks rows and columns but never the 3x3 blocks, so a block-only duplicate "
           "passes.",
   "java": """import java.util.*;

class Solution {
    public boolean isValidSudoku(char[][] board) {
        for (int r = 0; r < board.length; r++) {
            Set<Character> seen = new HashSet<>();
            for (char ch : board[r]) if (ch != '.' && !seen.add(ch)) return false;
        }
        for (int c = 0; c < 9; c++) {
            Set<Character> seen = new HashSet<>();
            for (int r = 0; r < board.length; r++) {
                if (c >= board[r].length) continue;
                char ch = board[r][c];
                if (ch != '.' && !seen.add(ch)) return false;
            }
        }
        return true;
    }
}""",
 },
},

# ------------------------------------------------------------------ 9
{
 "id": "longest-consecutive-sequence",
 "story": {
   "title": "How Long Were They Talking",
   "brief": "<p>Last question of the audit, and the only one that matters.</p>"
            "<p>You have every timestamp on which a transmission was received, dumped in "
            "no particular order across four decades. Contact was continuous for as long "
            "as the timestamps run <em>consecutively</em> — one tick, the next tick, the "
            "next.</p>"
            "<p>Find the longest unbroken run. Sorting would tell you, and sorting is "
            "O(n log n). There are a hundred thousand timestamps and the mandate says "
            "linear. Find the reason linear is possible.</p>",
   "directive": "Return the length of the longest run of consecutive integers. O(n).",
   "reward": "Two thousand and eleven consecutive ticks. Thirteen hours of unbroken contact "
             "on a single night in 1971 — and the archive lists that night as a maintenance "
             "shutdown with the array pointed at nothing. Ye Wenjie was not on shift. "
             "Somebody was."
 },
 "spec": {
   "statement": "<p>Given an unsorted array of integers <code>nums</code>, return the length "
                "of the longest consecutive elements sequence.</p>"
                "<p>You must write an algorithm that runs in <strong>O(n)</strong> time.</p>",
   "examples": [
     {"input": "nums = [100,4,200,1,3,2]", "output": "4",
      "explain": "The run [1,2,3,4] has length 4."},
     {"input": "nums = [0,3,7,2,5,8,4,6,0,1]", "output": "9",
      "explain": "0 through 8; the duplicate 0 does not extend it."},
   ],
   "constraints": ["0 <= nums.length <= 10^5", "-10^9 <= nums[i] <= 10^9"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public int longestConsecutive(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def longestConsecutive(self, nums: list[int]) -> int:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "longestConsecutive",
   "args": ["nums"], "arg_types": {"nums": "int[]"},
   "compare": "exact", "timeout": {"java": 10, "python": 10},
   "time_limit_ms": {"java": 200, "python": 1500},
 },
 "tests": [
   {"in": {"nums": [100, 4, 200, 1, 3, 2]}, "out": 4, "visible": True},
   {"in": {"nums": [0, 3, 7, 2, 5, 8, 4, 6, 0, 1]}, "out": 9, "visible": True},
   {"in": {"nums": []}, "out": 0, "visible": True},
   {"in": {"nums": [1]}, "out": 1},
   {"in": {"nums": [5, 5, 5, 5]}, "out": 1},
   {"in": {"nums": [-3, -2, -1, 0, 1]}, "out": 5},
   {"in": {"nums": [10, 30, 20, 40]}, "out": 1},
   {"in": {"nums": [1, 2, 0, 1]}, "out": 3},
   # Stress: a long run buried in scattered noise. O(n^2) cannot finish this.
   {"in": {"nums": list(range(3_000_000, 3_002_011))
                   + list(range(0, 2_000_000, 17))[:100000 - 2011]},
    "out": 2011},
 ],
 "hints": [
   "Sorting is the obvious route and it is the one you are being asked to avoid. What would "
   "let you jump straight to the start of a run instead of discovering it by ordering?",
   "Put everything in a hash set. Now a number is the *start* of a run exactly when "
   "n - 1 is not in the set — and only starts are worth walking from.",
   "For each n in the set, skip it unless n-1 is absent. Otherwise count upward while "
   "n+1, n+2, ... are present, and track the best length. Every element is visited at most "
   "twice overall — once in the skip test, once inside exactly one upward walk — so the "
   "whole thing is O(n) despite the nested loop.",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "hash-set-scan",
 "viz_input": {"nums": [100, 4, 200, 1, 3, 2]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int longestConsecutive(int[] nums) {
        Set<Integer> set = new HashSet<>();
        for (int n : nums) set.add(n);
        int best = 0;
        for (int n : set) {
            if (set.contains(n - 1)) continue;
            int len = 1;
            while (set.contains(n + len)) len++;
            best = Math.max(best, len);
        }
        return best;
    }
}""",
   "python": """class Solution:
    def longestConsecutive(self, nums):
        seen = set(nums)
        best = 0
        for n in seen:
            if n - 1 in seen:
                continue
            length = 1
            while n + length in seen:
                length += 1
            best = max(best, length)
        return best""",
 },
 "slow": {
   "note": 'Correct but walks up from every element with a linear scan for each step.',
   "java": """class Solution {
    public int longestConsecutive(int[] nums) {
        int best = 0;
        for (int x : nums) {
            int len = 1;
            while (contains(nums, x + len)) len++;
            best = Math.max(best, len);
        }
        return best;
    }
    private boolean contains(int[] a, int v) {
        for (int y : a) if (y == v) return true;
        return false;
    }
}""",
 },
 "wrong": {
   "note": "Sorts and counts runs but treats a duplicate as extending the run, so "
           "[5,5,5,5] returns 4 instead of 1.",
   "java": """import java.util.*;

class Solution {
    public int longestConsecutive(int[] nums) {
        if (nums.length == 0) return 0;
        Arrays.sort(nums);
        int best = 1, len = 1;
        for (int i = 1; i < nums.length; i++) {
            if (nums[i] == nums[i - 1] + 1 || nums[i] == nums[i - 1]) len++;
            else len = 1;
            best = Math.max(best, len);
        }
        return best;
    }
}""",
 },
},
]

CINEMATIC = {
 "codename": "RED COAST ECHO",
 "title": "End of Chapter One",
 "text": "The audit is closed. Here is what forty years of archive says, now that it has "
         "been read properly:\n\n"
         "A transmission left this planet in 1971. Something received it. Something "
         "answered — patiently, eleven messages, for four decades, on three carrier bands "
         "it had mapped through our own sun.\n\n"
         "And on one night in 1971, during a shutdown, with the array pointed at nothing, "
         "someone in Red Coast Base talked to it for thirteen hours.\n\n"
         "The eleventh message is the short one. It has been sitting in the archive, "
         "unread, since before you were born. Decoded, it is nine words:\n\n"
         "    DO NOT ANSWER. DO NOT ANSWER. DO NOT ANSWER.\n\n"
         "Somebody answered anyway.\n\n"
         "The PDC has read your report. You are being moved to fleet tracking, effective "
         "immediately — because two objects have just changed course, and they are closing "
         "from opposite ends of the Oort cloud."
}

if __name__ == "__main__":
    apply(1, MISSIONS, cinematic=CINEMATIC)
