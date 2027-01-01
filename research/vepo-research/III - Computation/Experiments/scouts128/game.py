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
    calls=[[z for z,(i,u) in enumerate(pairs) if u==j and (s>>i)&1] for j in range(p) for s in range(1,1<<n)]
    @cache
    def go(W,asked,left):
        ct['states']+=1
        if len(W)==1 and asked&required[W[0]]==required[W[0]]:
            return asked.bit_count()-opt[W[0]],Fraction(asked.bit_count(),opt[W[0]])
        best=[100,100]
        if left:
            for Z in calls:
                mask=sum(1<<z for z in Z)
                if asked&mask:continue
                parts={}
                for w in W:parts.setdefault(tuple(outcomes[w][z] for z in Z),[]).append(w)
                if len(parts)==1 and all(not (mask&required[w]) for w in W):continue
                worst=[0,0]
                for part in parts.values():
                    ct['branches']+=1
                    v=go(tuple(part),asked|mask,left-1)
                    worst=[max(a,b) for a,b in zip(worst,v)]
                    if all(a>=b for a,b in zip(worst,best)):break
                best=[min(a,b) for a,b in zip(worst,best)]
        return tuple(best)
    return [go(tuple(range(len(worlds))),0,p+k) for k in range(p)]
for n,p in [(1,3),(2,2),(3,2),(2,3)]:
    peak=[[0,0] for _ in range(p)]
    for masks in combinations_with_replacement(range(1<<p),n):
        rows=[{j for j in range(p) if m>>j&1} for m in masks]
        for k,v in enumerate(game(rows,p)):
            peak[k]=[max(x,y) for x,y in zip(v,peak[k])]
        assert ct['states']<=550000 and ct['branches']<=3000000
    for k,(loss,factor) in enumerate(peak):
        L=Fraction(n*p,max(n,p+k*(n-1)))
        assert loss==min(n*(p-1),(p-k)*(n-1))
        assert L<=factor<=1+L
        if p*(p-1-k)>=k*(n-1) or k==0:assert L==factor
    print(n,p,peak,ct,flush=True)

