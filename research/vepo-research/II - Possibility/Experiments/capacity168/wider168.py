from capacity168 import *
def baseline(n,rows,w):
    R=terms(rows)
    Q=groups(n,R)
    # Union of rejected arms with multiplicity and largest feasible size.
    states={0:(1,0)}
    for i in Q:
        a=sum((bool(i&r)<<k)|(bool(i&s)<<(k+len(R))) for k,(v,r,s) in enumerate(R))
        new=states.copy()
        h=i.bit_count()
        mult=(1<<h)-1
        w.charge('states',len(states))
        for m,(c,k) in states.items():
            t,z=new.get(m|a,(0,0))
            new[m|a]=t+c*mult,max(z,k+h)
            if len(new)>200000:raise OverflowError('resident')
        w['width']=max(w['width'],len(new))
        states=new
    H=Counter()
    ranks=[10**15]*(n+1)
    w.charge('bills',len(states)*len(R))
    for m,(c,k) in states.items():
        ok=m&(m>>len(R))
        v=sum(R[j.bit_length()-1][0] for j in bits(ok))
        H[v]+=c
        ranks[k]=min(ranks[k],v)
    for k in range(n,0,-1):ranks[k-1]=min(ranks[k-1],ranks[k])
    return H,ranks
def compare():
    for tag,n,paths,rows in graphs():
        R=terms(rows)
        Q=groups(n,R)
        w=Work()
        out,L,H=inspect(n,rows,w)
        x=0
        losses=[]
        for k in range(1,n+1):
            w.charge('greedy',len(Q)*len(R))
            v,j=min((cost(x|(y&-y),R),y&-y) for q in Q if (y:=q&~x))
            x|=j
            assert v>=L[k][0]
            if v>L[k][0]:losses.append((v-L[k][0],k))
        seen=0
        qs=[]
        for v,c in sorted(H.items()):
            seen+=c
            while len(qs)<3 and seen*100>=[5,50,95][len(qs)]*(1<<n):qs.append(v)
        b=Work()
        try:
            HH,z=baseline(n,rows,b)
            assert HH==H and z==[v for v,c,m in L]
        except OverflowError:b['cap']=1
        print(tag,len(losses),max(losses,default=None),qs,w['greedy'],dict(b))
    rng=Random(16801)
    checks=0
    for trial in range(100):
        n=2+trial%9
        rows=[(rng.randrange(6),rng.randrange(1<<n),rng.randrange(1<<n)) for _ in range(10)]
        out,L,H=inspect(n,rows,Work())
        V=[cost(m,rows) for m in range(1<<n)]
        assert H==Counter(V)
        for k,(v,num,m) in enumerate(L):
            col=[u for i,u in enumerate(V) if i.bit_count()==k]
            assert v==min(col) and num==col.count(v)
        checks+=len(V)
    print('tiny',checks)
if __name__=='__main__':compare()
