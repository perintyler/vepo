from pathlib import Path
p=Path(__file__).parent/'proxies.py'
s=p.read_text().replace('        active = []','''        remaining = best.added+original-sum(x.bit_count() for x in q) if best else None
        active = []''')
s=s.replace('                    options.append((a, b))','''                    if remaining is not None and not q[b] >> a & 1:
                        extra = 0
                        bit = 1 << b
                        for v in q:
                            if v & bit:
                                extra += (q[a] & ~v).bit_count()
                                if extra >= remaining:
                                    break
                        if extra >= remaining:
                            continue
                    options.append((a, b))''')
a=s.index('        def useful(i):')
b=s.index('        options, idx',a)
s=s[:a]+'''        # Replace all remaining occurrences of a one-sided proxy together.
        lefts = rights = 0
        for i in range(len(active)):
            lefts |= domains[2*i]
            rights |= domains[2*i+1]
        discard = 0
        for a in _bits((lefts ^ rights) & ~chosen):
            left = (lefts >> a) & 1
            candidates = (base[a] if left else up[a]) ^ (1 << a)
            for i, (x, y, _) in enumerate(active):
                if domains[2*i+1-left] >> a & 1:
                    candidates &= up[x] if left else base[y]
            if candidates:
                discard |= 1 << a

        def useful(i):
            return [(a, b) for a, b in active[i][2] if not (discard >> a | discard >> b) & 1]

'''+s[b:]
p.write_text(s)
