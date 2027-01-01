from resfix585 import *
from random import Random
from caller_propagation import propagate
def insert(F,z,w):
    w.charge('subsumption',len(F))
    if any(v&z==v for v in F):return False
    w.charge('prune',len(F))
    F[:]=[v for v in F if v&z!=z]
    w.charge('insertions',1,200000)
    F.append(z)
    return True
def prime(rows,units,w):
    pins,_=simplify_units(rows+[(t,) for L in units for t in L],w)
    pins.add(TRUE)
    B=defaultdict(list)
    watch=defaultdict(list)
    q=deque()
    waiting=set()
    def add(t,z):
        assert t in pins
        if insert(B[t],z,w) and t not in waiting:
            q.append(t)
            waiting.add(t)
    add(TRUE,0)
    for j,L in enumerate(units):
        for t in L:add(t,1<<j)
    for c in rows:
        w.charge('orient',len(c))
        if TRUE in c:continue
        # Use the full-set propagation only to orient rules.
        other=[i for i in c if -i not in pins]
        if len(other)!=1:continue
        t=other[0]
        assert t in pins
        H=tuple(sorted({-i for i in c if i!=t}))
        if not H:add(t,0)
        for i in H:watch[i].append((H,t))
    while q:
        j=q.popleft()
        waiting.remove(j)
        w.charge('events',len(watch[j]))
        for H,t in watch[j]:
            if B[t]==[0] or not all(B[i] for i in H):continue
            if len(H)==1:
                for z in B[j]:add(t,z)
                continue
            S=[0]
            for i in sorted(H,key=lambda i:len(B[i])):
                w.charge('products',len(S)*len(B[i]))
                new=[]
                for u in S:
                    for v in B[i]:
                        z=u|v
                        w.charge('bound',len(B[t]))
                        if not any(a&z==a for a in B[t]):insert(new,z,w)
                S=new
            for z in S:add(t,z)
    assert pins=={i for i,L in B.items() if L}
    return {i:sorted(F) for i,F in B.items() if F}
def build():
    p,R,C,J,H,ix,_=cached()
    A,rows,G=theory(p,C,ix)
    D=sorted(j for j in H if R[1].target[j])
    w=Work()
    L=[p.chunks[j][2:4] for j in D]
    B=prime(rows,L,w)
    print('derived',len(D),len(B),sum(map(len,B.values())),dict(w))
    return p,C,ix,A,rows,G,D,L,B
def main():
    p,C,ix,A,rows,G,D,L,B=build()
    for name,scope in [('physical',{t for t in B if abs(t)<pay}),('payment',{t for t in B if pay<=t<TRUE})]:
        S={t:B[t] for t in scope}
        print(name,len(S),Counter(m.bit_count() for sets in S.values() for m in sets),max(map(len,S.values())))
        joint={t:U for t,U in S.items() if any(z.bit_count()>1 for z in U)}
        print('joint',len(joint),sum(all(z.bit_count()>1 for z in U) for U in joint.values()))
        print('top',sorted([(len(U),t,max(z.bit_count() for z in U)) for t,U in joint.items()],reverse=True)[:10])
    w=Work()
    rng=Random(594)
    tests=[[],D]+[[j] for j in D]+[[j for j in D if rng.randrange(12)<d] for d in [1,3,6,10] for _ in range(100)]
    Z=propagate(p.chunks,tests,rows,w)
    columns=[sum(1<<i for i,S in enumerate(tests) if j in S) for j in D]
    for t,F in B.items():
        mask=0
        for m in F:
            v=(1<<len(tests))-1
            for j in bits(m):v&=columns[j]
            mask|=v
            w.charge('sample',1+m.bit_count())
        assert mask==Z.get(t,0)
    assert Z.keys()<=B.keys()
    print('samples',len(tests),dict(w))
    pairs=[]
    for j in [198,402,1425,1426,1431]:
        for k in [1591,1601,1605]:
            z=(1<<D.index(j))|(1<<D.index(k))
            pairs.append((j,k,[t-pay for t in B if pay<=t<TRUE and z in B[t]]))
    print('pairs',pairs)
    print('json',json.dumps([D,B],separators=(',',':')))
if __name__=='__main__':main()
