class MinStack:

    def __init__(self):
        self.st = []
        self.mins = []

    def push(self, val):
        self.st.append(val)
        self.mins.append(val if not self.mins else min(val, self.mins[-1]))

    def pop(self):
        self.st.pop()
        self.mins.pop()

    def top(self):
        return self.st[-1]

    def getMin(self):
        return self.mins[-1]
