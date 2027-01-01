from universal228 import *
rng=Random(228)
w=Work()
examples=expanded=longest=0
for it in range(64):
    d=rng.randrange(1,6)
    g=Groups(list(range(d)),[(-j-1,i+1)for j in range(d)for i in range(j)if rng.randrange(4)==0])
    A=[[rng.randrange(-2,3)for _ in range(d)]for _ in range(rng.randrange(1,6))]
    if it==0:A=[[0]*d]
    I=[x for x in range(1<<d)if all(not g.pred[b]&~x for b in bits(x))]
    D=[{x:sum(r[i]for i in range(d)if x>>i&1)for x in I}for r in A]
    def sequence(on):
        pins=0
        seq=[]
        while True:
            last=pins
            for j,F in enumerate(D):
                allowed=[x for x in I if (x&pins)==(pins if on else 0)]
                best=max(F[x]for x in allowed)
                nxt=g.universe^union((g.universe^x if on else x)for x in allowed if F[x]==best)
                if nxt!=pins:
                    seq.append((j,pins))
                    pins=nxt
            if pins==last:return seq,pins
    left,u=sequence(True)
    right,v=sequence(False)
    L,U=interval(g,A,Flow())
    assert (L,U)==(g.universe^v,u)
    free=u&v
    def scale(seq):
        cost=max(D[0].values())-min(D[0].values())
        runs=[]
        for j,m in reversed(seq):
            r=1+cost
            cost+=r*(max(D[j].values())-min(D[j].values()))
            runs.append((j,m,r))
        return runs[::-1],cost
    a,r=scale(left)
    b,s=scale(right)
    hard=r+s+1
    def advance(profile,m,F,n):
        w.charge('pairs',len(I)**2)
        return {y:n*F[y]+max(c-hard*((x^y)&m).bit_count()for x,c in profile.items())for y in I}
    def process(seq,full):
        p=dict.fromkeys(I,0)
        for j,m,n in seq:
            p=advance(p,m,D[j],1 if full else n)
            if full:
                for _ in range(n-1):p=advance(p,g.universe,D[j],1)
        return p
    length=1+sum(n for j,m,n in a+b)
    longest=max(longest,length)
    pl,pr=process(a,False),process(b,False)
    if length<=32:
        expanded+=1
        el,er=process(a,True),process(b,True)
        for p,q in [(el,pl),(er,pr)]:
            assert max(p.values())==max(q.values())
            assert [x for x in I if p[x]==max(p.values())]==[x for x in I if q[x]==max(q.values())]
    patterns={x&free for x in I}
    assert len(patterns)==counter(g,w)(free)
    for z in patterns:
        for l,q in [(pl,pr)]+([(el,er)]if length<=32 else []):
            leftval=advance(l,z,D[0],1)
            rightval=advance(q,free^z,D[0],0)
            V={x:leftval[x]+rightval[x]for x in I}
            assert {x&free for x in I if V[x]==max(V.values())}=={z}
        examples+=1
print('examples expanded longest work',examples,expanded,longest,w)
