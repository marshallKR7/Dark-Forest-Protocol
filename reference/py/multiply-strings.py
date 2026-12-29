class Solution:
    def multiply(self, num1, num2):
        if "0" in (num1, num2):
            return "0"
        res = [0] * (len(num1) + len(num2))
        a, b = num1[::-1], num2[::-1]
        for i in range(len(a)):
            for j in range(len(b)):
                d = int(a[i]) * int(b[j])
                res[i + j] += d
                res[i + j + 1] += res[i + j] // 10
                res[i + j] %= 10
        res = res[::-1]
        k = 0
        while k < len(res) and res[k] == 0:
            k += 1
        return "".join(map(str, res[k:]))
