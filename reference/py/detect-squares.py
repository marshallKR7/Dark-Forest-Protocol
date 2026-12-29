from collections import defaultdict


class DetectSquares:

    def __init__(self):
        self.pts = defaultdict(int)  # not self.count — that would shadow the count() method

    def add(self, point):
        self.pts[tuple(point)] += 1

    def count(self, point):
        qx, qy = point
        total = 0
        for (x, y), c in list(self.pts.items()):
            if abs(x - qx) != abs(y - qy) or x == qx:
                continue
            total += c * self.pts.get((x, qy), 0) * self.pts.get((qx, y), 0)
        return total
