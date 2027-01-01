from itertools import combinations,product
from collections import defaultdict
charge=0
def tick(n=1):
    global charge
    assert charge+n<=1200000
    charge+=n
def prep(a,b,w):
    n=a+b
    pts=list(product(range(a+1),range(b+1)))[1:-1]
    paths={}
    R={}
    for pos in combinations(range(n),a):
        z=''.join('A' if i in pos else 'B' for i in range(n))
        if 'A'*w in z or 'B'*w in z:continue
        x=tuple(z[:i].count('A') for i in range(n+1))
        paths[z]=x
        labels=[(c,z[:i+1].count(c)) for i,c in enumerate(z)]
        def answers(q):
            def taken(l):return l[1]<=q[int(l[0]=='B')]
            return frozenset((u,v) for j,u in enumerate(labels) if not taken(u)
                             for v in labels[j+1:j+1+w] if taken(v)) or frozenset([None])
        R[z]={p:answers(p) for p in pts}
    pairs=[]
    for lo,x in paths.items():
        for hi,y in paths.items():
            tick()
            if not all(i<=j for i,j in zip(x,y)):continue
            common=set()
            for q in pts:
                tick()
                ok=R[lo][q]&R[hi][q]
                if ok:common.add(q)
                def corner(z,r):
                    u,v=r
                    return z.index(u[0],0)>=0 and (z[:sum([u[1],v[1]])-1].count(u[0])==u[1] and
                        z[u[1]+v[1]-2:u[1]+v[1]]==u[0]+v[0])
                assert not ok or any(r is None or corner(lo if r[0][0]=='A' else hi,r) for r in ok)
            pairs.append((common,n-1+sum(j-i for i,j in zip(x,y)),{q for q in pts if None in R[lo][q] and None in R[hi][q]}))
    return pts,paths,R,pairs
def value(data,Q):
    pts,paths,R,pairs=data
    groups=defaultdict(set)
    signs=defaultdict(set)
    for z,x in paths.items():
        for r in product(*(R[z][q] for q in Q)):
            tick()
            groups[r].add(z)
            signs[tuple(None if s is None else s[0][0] for s in r)].add(z)
    def visible(Z):
        return {(i,t-i) for z in Z for t,i in enumerate(paths[z][1:-1],1)}-set(Q)
    best=-1; holes=0;hist=[]
    for r,Z in groups.items():
        tick()
        score=len(visible(Z))
        for col in zip(*(paths[z] for z in Z)):
            if len(set(col))!=max(col)-min(col)+1:holes+=1
        if score>best:best=score;hist=[]
        if score==best:hist.append(r)
    tick(len(pairs))
    pair=max(area-len(hit.intersection(Q)) for ok,area,hit in pairs if ok.issuperset(Q))
    sign=max(len(visible(Z)) for Z in signs.values())
    assert pair<=best<=sign
    return (best,pair,sign,holes),hist
if __name__=='__main__':
    for a,b in [(2,2),(2,3),(3,3)]:
        for w in range(2,a+b+1):
            data=prep(a,b,w)
            if not data[1]:continue
            failures=loss=holes=n=0;f=l=None
            for k in range(3):
                for Q in combinations(data[0],k):
                    (s,p,e,h),hist=value(data,Q)
                    n+=1;holes+=h
                    if s>p:
                        failures+=1
                        if f is None:f=(Q,s,p)
                    if e>s:
                        loss+=1
                        if l is None:l=(Q,e,s)
                    if w==a+b:assert s==p==e
                    if (a,b,w,Q)==(3,3,4,((0,3),(3,0))):print('sol',s,p,e,hist)
            print(a,b,w,n,failures,loss,holes,f,l,flush=True)
    print('units',charge)
