class WordDictionary:

    def __init__(self):
        self.root = {}

    def addWord(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True

    def search(self, word):
        def match(i, node):
            if i == len(word):
                return "$" in node
            ch = word[i]
            if ch == ".":
                return any(match(i + 1, child) for key, child in node.items() if key != "$")
            child = node.get(ch)
            return child is not None and match(i + 1, child)

        return match(0, self.root)
