from stream import invariant
from itertools import product
from collections import Counter
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'03-completions'))
from certain import challenge
stats=Counter()
for mask in range(64):
    g=tuple(tuple(j for j in range(i) if mask>>(i*(i-1)//2+j)&1) for i in range(4))
    for bits in range(16):
        p=[i for i in range(4) if bits>>i&1]
        if any(g[i] for i in p): continue
        for n in range(1,4):
            for xs in product(range(4),repeat=n):
                got=invariant(g,p,xs)
                assert got==(challenge(g,p,xs) is None),(g,p,xs,got)
                stats['stable' if got else 'unstable']+=1
print(dict(stats))
