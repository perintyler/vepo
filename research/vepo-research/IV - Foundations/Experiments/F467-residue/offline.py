from itertools import combinations
from collections import Counter
units=0
def charge():
    global units
    assert units<750000
    units+=1
for n in (5,8,11,14,17):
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
    def rest(s):
        return [(i,i+1,i+2) for i in range(s,n,3) for _ in range(3)]
    fives=[tuple(sorted((i,(i+1)%5,(i+2)%5))) for i in range(5)]+rest(5)
    guesses=[fives]
    if n>=8:
        guesses+=[list(combinations(range(4),3))+list(combinations(range(4,8),3))+rest(8),
                [tuple(map(int,t)) for t in '012 012 013 234 345 467 567 567'.split()]+rest(8)]
    best=min(score(ts)[0] for ts in guesses)
    sols=[]
    print(n,'controls',list(map(score,guesses)),flush=True)
    candidates={i:sorted([g for g in groups if g[0]==i],key=lambda g:(costs[g],g)) for i in range(n)}
    demand=[3]*n
    def walk(i,p,extra,ts):
        global best,sols
        charge()
        while i<n and demand[i]==0:i,p=i+1,0
        if i==n:
            q,d,r=score(ts)
            if q<best:sols=[]
            if q<=best:
                best=q
                sols.append((d,r,ts))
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
    print('winner',best,Counter((d,r) for d,r,ts in sols),sols[0][2],units,flush=True)
print('charged incl replay',2*units)
