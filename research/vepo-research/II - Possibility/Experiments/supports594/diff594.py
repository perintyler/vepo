from resfix585 import *
from random import Random
from caller_propagation import propagate
from heapq import heappush,heappop
def prime(rows,units,w):
    pins,_=simplify_units(rows+[(t,) for L in units for t in L],w)
    pins.add(TRUE)
    B=defaultdict(set)
    watch=defaultdict(list)
    queue=[]
    known=defaultdict(set)
    def below(Q,m):
        if not Q:return False
        if len(Q)<1<<m.bit_count():
            w.charge('list',len(Q))
            return any(a&m==a for a in Q)
        w.charge('lookup',1<<m.bit_count())
        z=m
        while z:
            if z in Q:return True
            z=(z-1)&m
        return 0 in Q
    def add(t,m):
        if m in known[t] or below(B[t],m):return
        w.charge('candidates',1,200000)
        known[t].add(m)
        heappush(queue,(m.bit_count(),m,t))
    add(TRUE,0)
    for i,L in enumerate(units):
        for t in L:add(t,1<<i)
    for c in rows:
        if TRUE in c:continue
        left=[t for t in c if -t not in pins]
        if len(left)==1:
            t=left[0]
            H={-i for i in c if i!=t}
            if not H:add(t,0)
            for i in sorted(H):watch[i].append((tuple(sorted(H-{i})),t))
    try:
        while queue:
            _,m,i=heappop(queue)
            if below(B[i],m):continue
            B[i].add(m)
            w.charge('total',1,200000)
            w.charge('events',len(watch[i]))
            for H,t in watch[i]:
                if not all(B[j] for j in H) or below(B[t],m):continue
                partial={m}
                for j in sorted(H,key=lambda h:len(B[h])):
                    w.charge('products',len(partial)*len(B[j]))
                    fresh=set()
                    for a in partial:
                        for b in B[j]:
                            z=a|b
                            if z not in fresh and not below(B[t],z):
                                if len(fresh)>=50000:raise OverflowError('fresh')
                                fresh.add(z)
                    partial=fresh
                for z in partial:add(t,z)
    except OverflowError as ex:
        print('stop',str(ex),dict(w),sorted([(len(c),i) for i,c in B.items()],reverse=True)[:10],m.bit_count(),i,t,H,len(partial))
        raise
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
