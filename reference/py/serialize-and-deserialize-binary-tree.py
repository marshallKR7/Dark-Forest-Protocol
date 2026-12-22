from collections import deque


class Codec:

    def serialize(self, root):
        out, q = [], deque([root])
        while q:
            n = q.popleft()
            if n is None:
                out.append("#")
                continue
            out.append(str(n.val))
            q.append(n.left)
            q.append(n.right)
        return ",".join(out)

    def deserialize(self, data):
        tok = data.split(",")
        if tok[0] == "#":
            return None
        root = TreeNode(int(tok[0]))
        q, i = deque([root]), 1
        while q:
            n = q.popleft()
            if tok[i] != "#":
                n.left = TreeNode(int(tok[i]))
                q.append(n.left)
            i += 1
            if tok[i] != "#":
                n.right = TreeNode(int(tok[i]))
                q.append(n.right)
            i += 1
        return root
