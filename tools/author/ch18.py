#!/usr/bin/env python3
"""Chapter 18 — MESSAGE IN A PHOTON, all 7 missions (Bit Manipulation).

Every expected output comes from a bit-level solver cross-checked against plain
arithmetic on random inputs: counting, sorting, string reversal of the binary
form, and Python's own integers.

Inputs for Reverse Bits and Number of 1 Bits are chosen so that LeetCode's older
statement (an unsigned 32-bit value) and its newer one (a non-negative int) give
the same answer: Number of 1 Bits uses positive values only, and Reverse Bits
uses even values up to 2^31 - 2, whose reversal never sets the sign bit.

Determinism: one seeded Random, and no test data built by iterating a set.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

rng = random.Random(18)
INT_MIN, INT_MAX = -2**31, 2**31 - 1


def t(args, out, vis=False):
    return {"in": args, "out": out, **({"visible": True} if vis else {})}


# ================================================================ solvers

def single(nums):
    x = 0
    for v in nums:
        x ^= v
    return x


def single_brute(nums):
    return next(v for v in nums if nums.count(v) == 1)


def popcount(n):
    c = 0
    while n:
        n &= n - 1
        c += 1
    return c


def count_bits(n):
    dp = [0] * (n + 1)
    for i in range(1, n + 1):
        dp[i] = dp[i >> 1] + (i & 1)
    return dp


def reverse_bits(n):
    out = 0
    for _ in range(32):
        out = (out << 1) | (n & 1)
        n >>= 1
    return out


def reverse_bits_brute(n):
    return int(format(n, "032b")[::-1], 2)


def missing(nums):
    x = len(nums)
    for i, v in enumerate(nums):
        x ^= i ^ v
    return x


def missing_brute(nums):
    have = set(nums)
    return next(k for k in range(len(nums) + 1) if k not in have)


def get_sum(a, b):
    mask = 0xFFFFFFFF
    while b & mask:
        a, b = (a ^ b) & mask, ((a & b) << 1) & mask
    a &= mask
    return a if a <= INT_MAX else a - 2**32


def reverse_int(x):
    sign = -1 if x < 0 else 1
    r = sign * int(str(abs(x))[::-1])
    return r if INT_MIN <= r <= INT_MAX else 0


def reverse_int_digits(x):
    """Pop/push with an overflow check before each push — the interview version."""
    res = 0
    neg = x < 0
    x = abs(x)
    while x:
        d = x % 10
        x //= 10
        if res > (INT_MAX - d) // 10:
            return 0
        res = res * 10 + d
    if neg:
        res = -res
    return res if res >= INT_MIN else 0


# ============================================================= generators

def single_case(pairs, lo, hi):
    vals = rng.sample(range(lo, hi + 1), pairs + 1)
    nums = vals[:-1] * 2 + [vals[-1]]
    rng.shuffle(nums)
    return nums


def missing_case(n):
    nums = list(range(n + 1))
    nums.remove(rng.randint(0, n))
    rng.shuffle(nums)
    return nums


def even_u31():
    return rng.randrange(0, INT_MAX, 2)


# ============================================================ self-checks

def _selfcheck():
    for _ in range(2000):
        nums = single_case(rng.randint(0, 6), -30, 30)
        assert single(nums) == single_brute(nums)

        n = rng.randint(1, INT_MAX)
        assert popcount(n) == bin(n).count("1")

        k = rng.randint(0, 300)
        assert count_bits(k) == [bin(i).count("1") for i in range(k + 1)]

        e = even_u31()
        assert reverse_bits(e) == reverse_bits_brute(e) and reverse_bits(e) <= INT_MAX

        m = missing_case(rng.randint(1, 30))
        assert missing(m) == missing_brute(m)

        a, b = rng.randint(-1000, 1000), rng.randint(-1000, 1000)
        assert get_sum(a, b) == a + b

        x = rng.choice([rng.randint(INT_MIN, INT_MAX), rng.randint(-10**6, 10**6)])
        assert reverse_int(x) == reverse_int_digits(x), x
    print("self-checks ok")


_selfcheck()


# ================================================================== missions

SN_BIG = single_case(14999, -30000, 30000)
SN_LAST = SN_BIG[:]
SN_LAST.remove(single(SN_BIG))
SN_LAST.sort()
SN_LAST.append(single(SN_BIG))  # the unpaired packet comes last, after sorted pairs

M_SINGLE = {
 "id": "single-number",
 "limits": {"nums.length": [1, 30000], "nums[i]": [-30000, 30000]},
 "story": {
   "title": "The Unpaired Packet",
   "brief": "<p>The final message goes out as packets, every packet sent twice for safety. "
            "The dish's echo log shows one packet that went out only once — its twin was "
            "lost when a capacitor failed.</p>"
            "<p>Every value in the log appears exactly twice except one. Find the one. The "
            "dish computer has almost no memory left: use constant extra space, in one "
            "pass.</p>",
   "directive": "Return the element that appears only once.",
   "reward": "The orphan packet is re-sent. Somewhere far away, a receiver now has the full "
             "set — if a receiver is listening."
 },
 "spec": {
   "statement": "<p>Given a <strong>non-empty</strong> array of integers <code>nums</code>, "
                "every element appears <em>twice</em> except for one. Find that single one.</p>"
                "<p>You must implement a solution with a linear runtime complexity and use "
                "only constant extra space.</p>",
   "examples": [
     {"input": "nums = [2,2,1]", "output": "1", "explain": None},
     {"input": "nums = [4,1,2,1,2]", "output": "4", "explain": None},
     {"input": "nums = [1]", "output": "1", "explain": None},
   ],
   "constraints": ["1 <= nums.length <= 3 * 10^4", "-3 * 10^4 <= nums[i] <= 3 * 10^4",
                   "Each element in the array appears twice except for one element which appears only once."],
 },
 "starters": {
   "java": "class Solution {\n    public int singleNumber(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def singleNumber(self, nums: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "singleNumber", "args": ["nums"], "arg_types": {"nums": "int[]"},
           "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 60, "python": 2000}},
 "tests": [t({"nums": a}, single(a), vis) for a, vis in [
     ([2, 2, 1], True), ([4, 1, 2, 1, 2], True), ([1], True), ([-1, -1, -2], False),
     ([0, 7, 7], False), ([30000, -30000, 30000], False), ([1, 1, 2, 2, 3], False),
     *[(single_case(p, -30000, 30000), False) for p in (5, 100, 2000)],
     (SN_BIG, False), (SN_LAST, False), (single_case(14999, -30000, 30000), False)]],
 "hints": [
   "Counting with a hash map works but uses O(n) memory, and sorting is O(n log n). The "
   "constraint asks for one pass and O(1) space — think about an operation that cancels "
   "pairs.",
   "XOR has exactly that property: a ^ a = 0, a ^ 0 = a, and the order does not matter "
   "(it is commutative and associative). XOR-ing everything leaves only the value without a "
   "partner.",
   "x = 0; for v in nums: x ^= v; return x. O(n) time, O(1) space — negative numbers work "
   "too, since XOR acts on the raw bits.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "bits", "viz_input": {"mode": "xor", "nums": [4, 1, 2, 1, 2]},
 "reference": {
   "java": """class Solution {
    public int singleNumber(int[] nums) {
        int x = 0;
        for (int v : nums) x ^= v;
        return x;
    }
}""",
   "python": """class Solution:
    def singleNumber(self, nums):
        x = 0
        for v in nums:
            x ^= v
        return x""",
 },
 "wrong": {
   "note": "Sorts and checks pairs two at a time, but forgets the case where the single "
           "value sorts to the very end — then it returns 0.",
   "java": """import java.util.*;

class Solution {
    public int singleNumber(int[] nums) {
        int[] a = nums.clone();
        Arrays.sort(a);
        for (int i = 0; i + 1 < a.length; i += 2)
            if (a[i] != a[i + 1]) return a[i];
        return 0;
    }
}""",
 },
 "slow": {
   "note": "Correct, but counts every value's copies with a full scan: O(n²).",
   "java": """class Solution {
    public int singleNumber(int[] nums) {
        for (int v : nums) {
            int c = 0;
            for (int w : nums) if (w == v) c++;
            if (c == 1) return v;
        }
        return 0;
    }
}""",
 },
}

M_POPCOUNT = {
 "id": "number-of-1-bits",
 "limits": {"n": [1, 2147483647]},
 "story": {
   "title": "Power Budget",
   "brief": "<p>The laser fires one pulse for every 1 bit in a word and stays dark for every "
            "0. Power is rationed to the last joule, so before each word goes out the "
            "operators need to know what it will cost.</p>"
            "<p>Given a positive integer, return the number of 1 bits in its binary "
            "representation (its Hamming weight).</p>",
   "directive": "Return the number of set bits in n.",
   "reward": "The budget closes with four joules to spare. The operators spend them on a "
             "single extra word: 'thanks'."
 },
 "spec": {
   "statement": "<p>Given a positive integer <code>n</code>, write a function that returns "
                "the number of set bits in its binary representation (also known as the "
                "<a href=\"https://en.wikipedia.org/wiki/Hamming_weight\">Hamming weight</a>).</p>",
   "examples": [
     {"input": "n = 11", "output": "3", "explain": "The binary string 1011 has a total of three set bits."},
     {"input": "n = 128", "output": "1", "explain": "The binary string 10000000 has a total of one set bit."},
     {"input": "n = 2147483645", "output": "30",
      "explain": "The binary string 1111111111111111111111111111101 has a total of thirty set bits."},
   ],
   "constraints": ["1 <= n <= 2^31 - 1"],
 },
 "starters": {
   "java": "class Solution {\n    public int hammingWeight(int n) {\n        \n    }\n}",
   "python": "class Solution:\n    def hammingWeight(self, n: int) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "hammingWeight", "args": ["n"], "arg_types": {"n": "int"}, "compare": "exact"},
 "tests": [t({"n": n}, popcount(n), vis) for n, vis in [
     (11, True), (128, True), (2147483645, True), (1, False), (2, False), (3, False),
     (2147483647, False), (1073741824, False), (1431655765, False), (65535, False),
     *[(rng.randint(1, INT_MAX), False) for _ in range(6)]]],
 "hints": [
   "Look at the lowest bit with n & 1, then shift n right by one, and repeat until n is 0. "
   "Make sure the loop keeps going while ANY bit remains — stopping at n > 1 misses the last "
   "one.",
   "A neater trick: n & (n - 1) clears exactly the lowest set bit (subtracting 1 flips that "
   "bit and every 0 below it). Count how many times you can do that before n becomes 0.",
   "count = 0; while n != 0: n &= n - 1; count++. The loop runs once per set bit — at most "
   "31 here. (In Java, use >>> rather than >> if you ever shift a negative value.)",
 ],
 "complexity": {"time": "O(number of set bits)", "space": "O(1)"},
 "viz": "bits", "viz_input": {"mode": "popcount", "n": 44},
 "reference": {
   "java": """class Solution {
    public int hammingWeight(int n) {
        int count = 0;
        while (n != 0) {
            n &= n - 1;
            count++;
        }
        return count;
    }
}""",
   "python": """class Solution:
    def hammingWeight(self, n):
        count = 0
        while n:
            count += n & 1
            n >>= 1
        return count""",
 },
 "wrong": {
   "note": "Shifts while n > 1 instead of n > 0, so the highest set bit is never counted — "
           "n = 1 reports 0.",
   "java": """class Solution {
    public int hammingWeight(int n) {
        int count = 0;
        while (n > 1) {
            count += n & 1;
            n >>= 1;
        }
        return count;
    }
}""",
 },
}

M_COUNTBITS = {
 "id": "counting-bits",
 "limits": {"n": [0, 100000]},
 "story": {
   "title": "The Budget Table",
   "brief": "<p>Counting bits word by word is too slow for the encoder, which needs the cost "
            "of every possible symbol code before it starts compressing.</p>"
            "<p>For every integer <code>i</code> from <code>0</code> to <code>n</code>, "
            "compute the number of 1 bits in <code>i</code>, and return them all as one "
            "array. Each entry should reuse what is already in the table.</p>",
   "directive": "Return the count of 1 bits for every number from 0 to n.",
   "reward": "The table builds in one sweep. The encoder starts picking the cheapest codes "
             "for the commonest words — 'we', 'were', 'here'."
 },
 "spec": {
   "statement": "<p>Given an integer <code>n</code>, return <em>an array</em> <code>ans</code> "
                "<em>of length</em> <code>n + 1</code> <em>such that for each</em> "
                "<code>i</code> (<code>0 &lt;= i &lt;= n</code>)<em>,</em> <code>ans[i]</code> "
                "<em>is the <strong>number of</strong></em> <code>1</code><em><strong>'s</strong> "
                "in the binary representation of</em> <code>i</code>.</p>",
   "examples": [
     {"input": "n = 2", "output": "[0,1,1]", "explain": "0 --> 0, 1 --> 1, 2 --> 10"},
     {"input": "n = 5", "output": "[0,1,1,2,1,2]",
      "explain": "0 --> 0, 1 --> 1, 2 --> 10, 3 --> 11, 4 --> 100, 5 --> 101"},
   ],
   "constraints": ["0 <= n <= 10^5"],
 },
 "starters": {
   "java": "class Solution {\n    public int[] countBits(int n) {\n        \n    }\n}",
   "python": "class Solution:\n    def countBits(self, n: int) -> List[int]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "countBits", "args": ["n"], "arg_types": {"n": "int"}, "compare": "exact"},
 "tests": [t({"n": n}, count_bits(n), vis) for n, vis in [
     (2, True), (5, True), (0, False), (1, False), (8, False), (16, False), (31, False),
     (100, False), (1023, False), (54321, False), (100000, False)]],
 "hints": [
   "Counting each number from scratch is O(n log n). But every number's bits are a smaller "
   "number's bits plus at most one more.",
   "Shifting i right by one drops its lowest bit: bits(i) = bits(i >> 1) + (that dropped "
   "bit, i & 1). Forgetting the + (i & 1) part counts every number as if it were odd.",
   "dp = [0] * (n + 1); for i in 1..n: dp[i] = dp[i >> 1] + (i & 1). Or dp[i] = dp[i & (i - "
   "1)] + 1, dropping the lowest set bit instead. O(n) time.",
 ],
 "complexity": {"time": "O(n)", "space": "O(n) for the output"},
 "viz": "bits", "viz_input": {"mode": "countbits", "n": 9},
 "reference": {
   "java": """class Solution {
    public int[] countBits(int n) {
        int[] dp = new int[n + 1];
        for (int i = 1; i <= n; i++) dp[i] = dp[i >> 1] + (i & 1);
        return dp;
    }
}""",
   "python": """class Solution:
    def countBits(self, n):
        dp = [0] * (n + 1)
        offset = 1
        for i in range(1, n + 1):
            if offset * 2 == i:
                offset = i
            dp[i] = 1 + dp[i - offset]
        return dp""",
 },
 "wrong": {
   "note": "Uses dp[i] = dp[i >> 1] + 1, forgetting that the dropped bit is only a 1 when i "
           "is odd.",
   "java": """class Solution {
    public int[] countBits(int n) {
        int[] dp = new int[n + 1];
        for (int i = 1; i <= n; i++) dp[i] = dp[i >> 1] + 1;
        return dp;
    }
}""",
 },
}

RB_EX1 = 43261596

M_REVBITS = {
 "id": "reverse-bits",
 "limits": {"n": [0, 2147483646]},
 "story": {
   "title": "Mirror Encoding",
   "brief": "<p>The receiving optics — whoever builds them — will read each 32-bit word from "
            "the opposite end. The operators reverse every word before transmission so that "
            "it arrives the right way round.</p>"
            "<p>Reverse the bits of a 32-bit word: bit 0 becomes bit 31, bit 1 becomes bit "
            "30, and so on. All 32 positions count, including the leading zeros.</p>",
   "directive": "Return the 32-bit value with n's bits in reverse order.",
   "reward": "Mirrored, every word now begins with the same three bits: 1, 0, 1 — the pattern "
             "the hull chart used to start every entry."
 },
 "spec": {
   "statement": "<p>Reverse bits of a given 32-bit integer <code>n</code> — bit "
                "<code>i</code> of the result is bit <code>31 - i</code> of <code>n</code>, "
                "counting leading zeros.</p>"
                "<p>The inputs here are even and at most <code>2<sup>31</sup> - 2</code>, so "
                "bit 0 is always 0 and the reversed value never sets the sign bit: it fits in "
                "a signed 32-bit int in every language.</p>",
   "examples": [
     {"input": "n = 43261596", "output": "964176192",
      "explain": "Binary 00000010100101000001111010011100 reversed is "
                 "00111001011110000010100101000000, which is 964176192."},
     {"input": "n = 2147483644", "output": "1073741822",
      "explain": "Binary 01111111111111111111111111111100 reversed is "
                 "00111111111111111111111111111110, which is 1073741822."},
   ],
   "constraints": ["0 <= n <= 2^31 - 2", "n is even."],
 },
 "starters": {
   "java": "class Solution {\n    public int reverseBits(int n) {\n        \n    }\n}",
   "python": "class Solution:\n    def reverseBits(self, n: int) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "reverseBits", "args": ["n"], "arg_types": {"n": "int"}, "compare": "exact"},
 "tests": [t({"n": n}, reverse_bits(n), vis) for n, vis in [
     (RB_EX1, True), (2147483644, True), (0, False), (2, False), (4, False), (6, False),
     (1073741824, False), (2147483646, False), (65536, False), (1431655764, False),
     *[(even_u31(), False) for _ in range(6)]]],
 "hints": [
   "Reversing the binary STRING of n is not enough: Integer.toBinaryString drops leading "
   "zeros, and those zeros become trailing bits of the answer. You must treat n as exactly "
   "32 bits.",
   "Build the answer one bit at a time: shift the result left to make room, copy n's lowest "
   "bit into it, then shift n right. After exactly 32 rounds, n's first bit has become the "
   "result's last.",
   "out = 0; repeat 32 times: out = (out << 1) | (n & 1); n >>>= 1. O(1) — always 32 steps. "
   "(Swapping halves, then quarters, then bytes with masks also works in 5 steps.)",
 ],
 "complexity": {"time": "O(1) — 32 steps", "space": "O(1)"},
 "viz": "bits", "viz_input": {"mode": "reverse", "n": 43261596},
 "reference": {
   "java": """class Solution {
    public int reverseBits(int n) {
        int out = 0;
        for (int i = 0; i < 32; i++) {
            out = (out << 1) | (n & 1);
            n >>>= 1;
        }
        return out;
    }
}""",
   "python": """class Solution:
    def reverseBits(self, n):
        out = 0
        for i in range(32):
            out |= ((n >> i) & 1) << (31 - i)
        return out""",
 },
 "wrong": {
   "note": "Reverses Integer.toBinaryString(n), which has no leading zeros, so the result is "
           "missing all the low-order zeros those leading zeros should have become.",
   "java": """class Solution {
    public int reverseBits(int n) {
        String rev = new StringBuilder(Integer.toBinaryString(n)).reverse().toString();
        return (int) Long.parseLong(rev, 2);
    }
}""",
 },
}

M_MISSING = {
 "id": "missing-number",
 "limits": {"nums.length": [1, 10000], "nums[i]": [0, 10000]},
 "story": {
   "title": "The Missing Frame",
   "brief": "<p>The message is split into <code>n + 1</code> frames numbered "
            "<code>0</code> to <code>n</code>. The transmit log lists the frames that have "
            "gone out — every number exactly once, in no particular order — and exactly one "
            "is missing.</p>"
            "<p>Find the missing frame number, in one pass and constant extra space.</p>",
   "directive": "Return the only number in [0, n] missing from nums.",
   "reward": "Frame zero — the header, the part that says what the rest is. It goes out last, "
             "and the message is complete."
 },
 "spec": {
   "statement": "<p>Given an array <code>nums</code> containing <code>n</code> distinct "
                "numbers in the range <code>[0, n]</code>, return <em>the only number in the "
                "range that is missing from the array.</em></p>",
   "examples": [
     {"input": "nums = [3,0,1]", "output": "2",
      "explain": "n = 3 since there are 3 numbers, so all numbers are in the range [0,3]. 2 is "
                 "the missing number in the range since it does not appear in nums."},
     {"input": "nums = [0,1]", "output": "2",
      "explain": "n = 2 since there are 2 numbers, so all numbers are in the range [0,2]. 2 is "
                 "the missing number in the range since it does not appear in nums."},
     {"input": "nums = [9,6,4,2,3,5,7,0,1]", "output": "8", "explain": None},
   ],
   "constraints": ["n == nums.length", "1 <= n <= 10^4", "0 <= nums[i] <= n",
                   "All the numbers of nums are unique."],
 },
 "starters": {
   "java": "class Solution {\n    public int missingNumber(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def missingNumber(self, nums: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "missingNumber", "args": ["nums"], "arg_types": {"nums": "int[]"},
           "compare": "exact"},
 "tests": [t({"nums": a}, missing(a), vis) for a, vis in [
     ([3, 0, 1], True), ([0, 1], True), ([9, 6, 4, 2, 3, 5, 7, 0, 1], True), ([0], False), ([1], False),
     ([1, 2], False), ([2, 0], False),
     *[(missing_case(n), False) for n in (10, 100, 1000)],
     (missing_case(10000), False), (list(range(10000)), False), (list(range(1, 10001)), False)]],
 "hints": [
   "Sorting and scanning for the first gap is O(n log n), and it needs care when the gap is "
   "at the very end (the missing number is n).",
   "Arithmetic: the full range 0..n sums to n(n + 1)/2; subtract the array's sum. Or XOR: "
   "XOR every index 0..n with every value — each present number cancels with its index, and "
   "only the missing one survives.",
   "x = n; for i in 0..n-1: x ^= i ^ nums[i]; return x. O(n) time, O(1) space, and no "
   "overflow to worry about.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "bits", "viz_input": {"mode": "missing", "nums": [3, 0, 1]},
 "reference": {
   "java": """class Solution {
    public int missingNumber(int[] nums) {
        int x = nums.length;
        for (int i = 0; i < nums.length; i++) x ^= i ^ nums[i];
        return x;
    }
}""",
   "python": """class Solution:
    def missingNumber(self, nums):
        n = len(nums)
        return n * (n + 1) // 2 - sum(nums)""",
 },
 "wrong": {
   "note": "Sorts and returns the first index whose value does not match — but when nothing "
           "is out of place (the missing number is n itself) it returns 0.",
   "java": """import java.util.*;

class Solution {
    public int missingNumber(int[] nums) {
        int[] a = nums.clone();
        Arrays.sort(a);
        for (int i = 0; i < a.length; i++) if (a[i] != i) return i;
        return 0;
    }
}""",
 },
}

M_SUM = {
 "id": "sum-of-two-integers",
 "limits": {"a": [-1000, 1000], "b": [-1000, 1000]},
 "story": {
   "title": "The Broken Adder",
   "brief": "<p>The dish computer's arithmetic unit is fried. Its logic gates still work — "
            "AND, OR, XOR, shifts — but the <code>+</code> and <code>-</code> circuits are "
            "dead, and the pointing calculations still need sums.</p>"
            "<p>Add two integers using only bitwise operations: no <code>+</code>, no "
            "<code>-</code>. Negative numbers must work too.</p>",
   "directive": "Return a + b without using the operators + and -.",
   "reward": "The dish swings onto its last target using sums built from nothing but gates. "
             "The operators find this oddly comforting."
 },
 "spec": {
   "statement": "<p>Given two integers <code>a</code> and <code>b</code>, return <em>the sum "
                "of the two integers without using the operators</em> <code>+</code> "
                "<em>and</em> <code>-</code>.</p>",
   "examples": [
     {"input": "a = 1, b = 2", "output": "3", "explain": None},
     {"input": "a = 2, b = 3", "output": "5", "explain": None},
   ],
   "constraints": ["-1000 <= a, b <= 1000"],
 },
 "starters": {
   "java": "class Solution {\n    public int getSum(int a, int b) {\n        \n    }\n}",
   "python": "class Solution:\n    def getSum(self, a: int, b: int) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "getSum", "args": ["a", "b"], "arg_types": {"a": "int", "b": "int"},
           "compare": "exact"},
 "tests": [t({"a": a, "b": b}, get_sum(a, b), vis) for (a, b), vis in [
     ((1, 2), True), ((2, 3), True), ((0, 0), False), ((-1, 1), False), ((-1, -1), False),
     ((1000, 1000), False), ((-1000, -1000), False), ((-12, -8), False), ((7, -3), False),
     ((-1000, 999), False), ((511, 1), False), ((1, -1000), False), ((-512, 512), False),
     *[((rng.randint(-1000, 1000), rng.randint(-1000, 1000)), False) for _ in range(6)]]],
 "hints": [
   "Add in binary as on paper. Without carries, a + b is just a ^ b (1 + 0 = 1, 1 + 1 = 0). "
   "The carries are exactly the positions where both bits are 1: (a & b), shifted one place "
   "left.",
   "So a + b = (a ^ b) + ((a & b) << 1) — another addition, but the carry moves left each "
   "round and eventually disappears. Repeat until there is no carry. XOR alone forgets the "
   "carries entirely.",
   "Java: while b != 0: carry = (a & b) << 1; a ^= b; b = carry. Two's complement makes "
   "negatives just work. Python ints are unbounded, so mask with 0xFFFFFFFF each round and "
   "convert back: if a > 0x7FFFFFFF, return a - 2^32 (subtraction only to restore the sign "
   "— or ~(a ^ 0xFFFFFFFF)).",
 ],
 "complexity": {"time": "O(1) — at most 32 rounds", "space": "O(1)"},
 "viz": "bits", "viz_input": {"mode": "sum", "a": 11, "b": 7},
 "reference": {
   "java": """class Solution {
    public int getSum(int a, int b) {
        while (b != 0) {
            int carry = (a & b) << 1;
            a ^= b;
            b = carry;
        }
        return a;
    }
}""",
   "python": """class Solution:
    def getSum(self, a, b):
        mask = 0xFFFFFFFF
        while b & mask:
            a, b = (a ^ b) & mask, ((a & b) << 1) & mask
        a &= mask
        return a if a <= 0x7FFFFFFF else ~(a ^ mask)""",
 },
 "wrong": {
   "note": "Returns a ^ b — the sum without any carries, right only when no bit position "
           "holds a 1 in both numbers.",
   "java": """class Solution {
    public int getSum(int a, int b) {
        return a ^ b;
    }
}""",
 },
}

M_REVINT = {
 "id": "reverse-integer",
 "limits": {"x": [-2147483648, 2147483647]},
 "story": {
   "title": "The Final Checksum",
   "brief": "<p>The last word of the message is a checksum: the frame count written "
            "backwards, digit by digit, so a receiver can check it read the stream in the "
            "right order. The sign stays where it is.</p>"
            "<p>Reverse the digits of a signed 32-bit integer. If the reversed value would "
            "fall outside the 32-bit signed range, return <code>0</code> instead — and "
            "assume the machine cannot hold 64-bit values, so you must catch the overflow "
            "before it happens.</p>",
   "directive": "Return x with its digits reversed, or 0 if that overflows 32 bits.",
   "reward": "The checksum fits. It is the last thing the dish ever sends."
 },
 "spec": {
   "statement": "<p>Given a signed 32-bit integer <code>x</code>, return <code>x</code> "
                "<em>with its digits reversed</em>. If reversing <code>x</code> causes the "
                "value to go outside the signed 32-bit integer range <code>[-2<sup>31</sup>, "
                "2<sup>31</sup> - 1]</code>, then return <code>0</code>.</p>"
                "<p><strong>Assume the environment does not allow you to store 64-bit "
                "integers (signed or unsigned).</strong></p>",
   "examples": [
     {"input": "x = 123", "output": "321", "explain": None},
     {"input": "x = -123", "output": "-321", "explain": None},
     {"input": "x = 120", "output": "21", "explain": None},
   ],
   "constraints": ["-2^31 <= x <= 2^31 - 1"],
 },
 "starters": {
   "java": "class Solution {\n    public int reverse(int x) {\n        \n    }\n}",
   "python": "class Solution:\n    def reverse(self, x: int) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "reverse", "args": ["x"], "arg_types": {"x": "int"}, "compare": "exact"},
 "tests": [t({"x": x}, reverse_int(x), vis) for x, vis in [
     (123, True), (-123, True), (120, True), (0, False), (1534236469, False), (-2147483648, False),
     (2147483647, False), (1463847412, False), (-1463847412, False), (1563847412, False),
     (-2147483412, False), (1000000003, False), (-10, False), (900000000, False),
     *[(rng.randint(INT_MIN, INT_MAX), False) for _ in range(6)]]],
 "hints": [
   "Pop the last digit with x % 10, push it onto the result with result * 10 + digit, and "
   "drop it from x with x / 10. In Java and C, % and / truncate towards zero, so negative "
   "numbers simply produce negative digits — the sign takes care of itself.",
   "The catch is overflow: result * 10 + digit may exceed 2^31 - 1 (or go below -2^31) "
   "before you notice. Check BEFORE pushing: if result > MAX / 10, or result == MAX / 10 "
   "and digit > 7, return 0 (mirror it for negatives: < MIN / 10, or == and digit < -8).",
   "Without a pre-check, 1534236469 reverses to 9646324351 and wraps to garbage. In Python, "
   "work with abs(x) and the sign separately, then range-check the result. O(log |x|) time.",
 ],
 "complexity": {"time": "O(log |x|)", "space": "O(1)"},
 "viz": "bits", "viz_input": {"mode": "revint", "x": 1534236469},
 "reference": {
   "java": """class Solution {
    public int reverse(int x) {
        int res = 0;
        while (x != 0) {
            int d = x % 10;
            x /= 10;
            if (res > Integer.MAX_VALUE / 10 || (res == Integer.MAX_VALUE / 10 && d > 7)) return 0;
            if (res < Integer.MIN_VALUE / 10 || (res == Integer.MIN_VALUE / 10 && d < -8)) return 0;
            res = res * 10 + d;
        }
        return res;
    }
}""",
   "python": """class Solution:
    def reverse(self, x):
        MAX = 2**31 - 1
        sign = -1 if x < 0 else 1
        x = abs(x)
        res = 0
        while x:
            d = x % 10
            x //= 10
            if res > (MAX - d) // 10:
                return 0
            res = res * 10 + d
        res *= sign
        return res if -2**31 <= res <= MAX else 0""",
 },
 "wrong": {
   "note": "Reverses the digits without any overflow check, so 1534236469 wraps around to a "
           "meaningless number instead of returning 0.",
   "java": """class Solution {
    public int reverse(int x) {
        int res = 0;
        while (x != 0) {
            res = res * 10 + x % 10;
            x /= 10;
        }
        return res;
    }
}""",
 },
}


MISSIONS = [M_SINGLE, M_POPCOUNT, M_COUNTBITS, M_REVBITS, M_MISSING, M_SUM, M_REVINT]

CINEMATIC = {
 "codename": "MESSAGE IN A PHOTON",
 "title": "End of Chapter Eighteen",
 "text": "The message is four hundred and twelve kilobytes.\n\n"
         "It holds the shape of a sunflower and the proof that there are infinitely many "
         "primes. It holds the sound of rain, a recipe for bread, the hull chart's wake that "
         "ended here, and the reasons the colony stayed when it could not leave. It holds a "
         "single line about the fold, written by someone who watched it come: not 'beware', "
         "but 'we were here, and we were curious until the end'.\n\n"
         "Every packet was counted and paired, every word mirrored, every frame accounted "
         "for. The dish fires the last checksum at dawn, and the laser goes dark.\n\n"
         "Behind the inner moon, the flat region arrives a little after noon. It is very "
         "quiet. There is nothing left to compute.\n\n"
         "Somewhere out past the wakes, eleven light-years along a path that the optimiser "
         "chose, a probe barely heavier than a person turns its sail toward a faint, "
         "steady light — and begins, slowly, to listen.\n\n"
         "THE DARK FOREST PROTOCOL IS COMPLETE."
}

if __name__ == "__main__":
    apply(18, MISSIONS, cinematic=CINEMATIC)
