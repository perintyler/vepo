from itertools import product
largest = {}
literals = 0
extensions = 0
for m in range(1, 7):
    for p in product('01', repeat=m):
        p = ''.join(p)
        step = {
            c: tuple(max(k for k in range(m + 1) if (p[:q] + c).endswith(p[:k]))
                     if q < m else m for q in range(m + 1))
            for c in '012'
        }
        identity = tuple(range(m + 1))
        seen = {identity}
        pending = [identity]
        for t in pending:
            for a in step.values():
                extensions += 1
                assert extensions <= 20000
                u = tuple(a[q] for q in t)
                if u not in seen:
                    seen.add(u)
                    pending.append(u)
        assert len(seen) <= m*m + (m-1)*(m-2)//2 + 2
        if p == '0'*(m-1) + '1':
            family = set()
            for a in range(m-1):
                for b in range(m):
                    t = identity
                    for c in '0'*a + '1' + '0'*b:
                        t = tuple(step[c][q] for q in t)
                    assert t[0] == b
                    assert tuple(q for q in t if q == m) == (m,)*(a+2)
                    family.add(t)
            assert len(family) == m*(m-1)
        largest[m] = max(largest.get(m, 0), len(seen))
        literals += 1
print(literals, extensions, largest)
