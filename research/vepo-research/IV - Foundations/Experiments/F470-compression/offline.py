from itertools import combinations
from collections import Counter
units=0
def charge():
    global units
    assert units<1100000
    units+=1
for n in (8,11,14,17,20,23,26,29):
    groups=list(combinations(range(n),3))
    windows=[set(range(i,j)) for i in range(n) for j in [*range(i+1,n+1),n]]
    masks={g:sum(1<<j for j,w in enumerate(windows) if 0<len(w.intersection(g))<3) for g in groups}
    costs={g:b.bit_count()-2*n-1 for g,b in masks.items()}
    def score(ts):
        mass=sum(masks[t].bit_count() for t in ts)
        one=two=0
        for t in ts:
            b=masks[t]
            one,two=one&~b|b&~(one|two),two&~b|one&b
        r=one.bit_count()+2*two.bit_count()
        return (5*mass+r)//3,mass-n*(2*n+1),r

    base=(10*n*n+21*n-37)//3
    best=base+4
    sols=[]
    expected=set()
    for pattern in ('012 012 034 134 234','012 013 014 234 234','012 012 013 234 345 467 567 567'):
        rows=[tuple(map(int,t)) for t in pattern.split()]
        for s in range(0,n-len(rows)+1,3):
            ordinary=[(i,i+1,i+2) for i in [*range(0,s,3),*range(s+len(rows),n,3)] for a in range(3)]
            ts=tuple(sorted(ordinary+[tuple(s+x for x in t) for t in rows]))
            expected.add(ts)
            assert score(ts)[0]==base+2*(len(rows)==8)
    candidates={i:sorted([g for g in groups if g[0]==i],key=lambda g:(costs[g],g)) for i in range(n)}
    demand=[3]*n
    def walk(i,p,extra,ts):
        global best,sols
        charge()
        while i<n and demand[i]==0:i,p=i+1,0
        if i==n:
            q,d,r=score(ts)
            if q<=best:sols.append((q-base,tuple(sorted(ts))))
            return
        for j in range(p,len(candidates[i])):
            charge()
            g=candidates[i][j]
            updated=extra+costs[g]
            if 5*(n*(2*n+1)+updated)>3*best:break
            if any(demand[x]==0 for x in g):continue
            for x in g:demand[x]-=1
            walk(i,j,updated,ts+[g])
            for x in g:demand[x]+=1
    walk(0,0,0,[])
    a={t for q,t in sols}
    print(n,base,Counter(q for q,t in sols),'extra',len(a-expected),'missed',len(expected-a),next(iter(a-expected),None),units,flush=True)
print('charged incl replay',2*units)
