"""Zero-charge reports when a graph declares forbidden waits."""
from math import isqrt

from progress import _bits


class Common:
    """Report the checks that might not have finished. May need exponential space."""
    def __init__(self, graph, budget=20_000):
        self.graph = tuple(graph)
        n = len(self.graph)
        self.all = (1 << n)-1
        seen = {self.all}
        for i, row in enumerate(self.graph):
            if (row < 0 or row >> n or row >> i & 1
                    or any(not self.graph[j] >> i & 1 for j in _bits(row))):
                raise ValueError("expected simple undirected graph")
            seen |= {x & row for x in seen}
            if len(seen) > budget:
                raise OverflowError("intersection budget")
        self.tags = tuple(sorted(seen))
        self.rank = {x: i for i, x in enumerate(self.tags)}

    def label(self, writes):
        if writes < 0 or writes & ~self.all:
            raise ValueError("unknown write")
        missing = self.all
        for i in _bits(writes):
            missing &= self.graph[i]
        return self.rank[missing]

    def merge(self, a, b):
        if min(a, b) < 0:
            raise ValueError("negative label")
        return self.rank[self.tags[a] & self.tags[b]]

    def tests(self, label):
        if label < 0:
            raise ValueError("negative label")
        return self.all ^ self.tags[label]


class Affine:
    """A large implicit instance with constant-size intersection descriptions.

    0 encodes universe, 1 empty, 2+i a neighborhood, 2+n+i a singleton.
    Take primes >=5 so neighborhoods have distinct sizes from singletons.
    """
    def __init__(self, p):
        if p < 5 or any(p % i == 0 for i in range(2, isqrt(p)+1)):
            raise ValueError("expected a prime at least five")
        self.p = p
        self.n = p*(p-1)
        self.size = 2*self.n+2

    def point(self, i):
        if not 0 <= i < self.n:
            raise ValueError("unknown file")
        a, k = divmod(i, self.p-1)
        return a, (a*a*((self.p+1)//2)+1+k) % self.p

    def neighbor(self, i, j):
        a, b = self.point(i)
        c, d = self.point(j)
        return (a*c-b-d) % self.p == 0

    def missing(self, tag, j):
        if not 0 <= tag < self.size or not 0 <= j < self.n:
            raise ValueError("unknown tag or file")
        if tag < 2:
            return tag == 0
        if tag < self.n+2:
            return self.neighbor(tag-2, j)
        return tag == self.n+2+j

    def merge(self, x, y):
        if not 0 <= x < self.size or not 0 <= y < self.size:
            raise ValueError("unknown tag")
        x, y = sorted((x, y))
        if x == y or x == 0:
            return y
        if x == 1:
            return 1
        if y >= self.n+2:
            return y if self.missing(x, y-self.n-2) else 1
        a, b = self.point(x-2)
        c, d = self.point(y-2)
        if a == c:
            return 1
        p = self.p
        u = ((b-d)*pow(a-c, -1, p)) % p
        v = (a*u-b) % p
        k = (v-u*u*((p+1)//2)) % p
        if not k:
            return 1
        return self.n+2+u*(p-1)+k-1
