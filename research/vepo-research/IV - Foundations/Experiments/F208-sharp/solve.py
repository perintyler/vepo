from itertools import permutations
from collections import Counter
ops=0
def run(p):
    n=len(p)
    rows=list(range(n))
    cols=list(range(n))
    used=set()
    seen={}
    def wave(rectangles):
        S={(rows[i],cols[j]) for a,b in rectangles for i in range(a,len(rows)) for j in range(b)}-used
        used.update(S)
        for r in list(rows):
            if (r,p[r]) in S:
                seen[r]=p[r]
                rows.remove(r)
                cols.remove(p[r])
        return len(S)
    if n==1:return (0,0,0,0)
    h=n//2
    a=wave([(h,h)])
    k=n-len(rows)
    if n>4:
        s=len(rows)
        # Among closed prefix boundaries, take the earliest one at or beyond i−2.
        # A boundary t is closed enough when at most t+2 rows have prefix <t.
        m=[0]*h+[h-k]*(s-h)
        cuts=[(i,next(t for t in range(i-1,s+1) if sum(x<t for x in m)<=t+2)) for i in range(2,s)]
        b=wave(cuts)
    else:b=0
    c=wave([(i,i) for i in range(1,len(rows))])
    seen.update(zip(rows,cols))
    assert all(seen[i]==p[i] for i in range(n))
    return k,a,b,c
for n in range(1,9):
    best=0
    stats=Counter()
    for p in permutations(range(n)):
        assert ops<60000
        ops+=1
        z=run(p)
        k,a,b,c=z
        stats[z]+=1
        best=max(best,a+b+c)
    print(n,best,n*(n-1)//2,ops,sorted(stats.items()),flush=True)
