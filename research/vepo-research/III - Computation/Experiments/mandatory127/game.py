from itertools import combinations_with_replacement
from collections import Counter
from functools import cache
from fractions import Fraction
import sys
print(sys.version)
ct=Counter()
def game(rows,p):
    n=len(rows)
    pairs=[(i,j) for i in range(n) for j in range(p)]
    worlds=[(a,h) for a in range(1<<n) for h in range(1<<p) if a or not h]
    outcomes=[[(-1 if not (a>>i&1) else (h>>j&1)) for i,j in pairs] for a,h in worlds]
    required=[sum(1<<z for z,(i,j) in enumerate(pairs) if v[z]==1 and j in rows[i]) for v in outcomes]
    # Enumerate distinguishing sets, requiring each independent payload only on its live branch.
    opt=[]
    for w,v in enumerate(outcomes):
        diff=[sum(1<<z for z,u in enumerate(o) if v[z]!=u) for o in outcomes if o!=v]
        opt.append(min(s.bit_count() for s in range(1<<len(pairs)) if s&required[w]==required[w] and all(s&d for d in diff)))
    @cache
    def go(W,asked):
        ct['states']+=1
        if len(W)==1:
            w,=W
            return Fraction((asked|required[w]).bit_count(),opt[w])
        best=Fraction(n*p)
        for z,_ in enumerate(pairs):
            if asked>>z&1:continue
            # Determined responses with an unread compulsory payload can wait until later.
            parts={}
            for w in W:parts.setdefault(outcomes[w][z],[]).append(w)
            if len(parts)==1:continue
            worst=0
            for part in parts.values():
                ct['branches']+=1
                worst=max(worst,go(tuple(part),asked|1<<z))
                if worst>=best:break
            best=min(best,worst)
        return best
    return go(tuple(range(len(worlds))),0)
for n,p in [(1,3),(2,2),(3,2),(2,3)]:
    for masks in combinations_with_replacement(range(1<<p),n):
        rows=[{j for j in range(p) if m>>j&1} for m in masks]
        x=game(rows,p)
        assert x<=Fraction(3,2)
        if masks==(0,3) and p==2:assert x==Fraction(3,2)
        if max(map(len,rows))<=1:assert x==1
        ct[str(x)]+=1
        assert ct['states']<500000 and ct['branches']<3000000
    print(n,p,ct,flush=True)

