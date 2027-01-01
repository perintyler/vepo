from tag189 import *
def partitions(n):
    if n==1:
        yield (0,)
    else:
        for p in partitions(n-1):
            for i in range(max(p)+2):yield p+(i,)
def run():
    rng=Random(18902)
    totals=Counter()
    for _ in range(128):
        n=rng.randint(1,6)
        a=Groups(list(range(n)),[(-i,j) for i in range(1,n+1) for j in range(1,i) if rng.random()<0.21])
        states=[m for m in range(1<<n) if all(not a.pred[b]&~m for b in bits(m))]
        ix={m:i for i,m in enumerate(states)}
        moves=[[ix[act(a,x,b,add)] for b in a.pred for add in [False,True]] for x in states]
        def query():
            k,h,j=rng.choices(list(a.pred),k=3)
            return [(x&k,x&(h if x&k else j)) for x in states]
        qs=[query() for _ in range(rng.randrange(1,7))]
        C=sum(b for b in a.pred if any(len({q[i]!=q[ix[x^b]] for i,x in enumerate(states) if x&b and not x&a.succ[b]})>1 for q in qs))
        def stable(tag):
            for q in [len(states)*[None],*qs]:
                out=list(zip(tag,q))
                seen={}
                for i,m in enumerate(moves):
                    vals=tuple(out[j] for j in m)
                    if seen.setdefault(out[i],vals)!=vals:return False
            return True
        pred=[x&C for x in states]
        assert stable(pred)
        totals.update(states=len(states))
        if len(states)<=6:
            totals['minima']+=1
            best=len(states)
            for p in partitions(len(states)):
                totals['partitions']+=1
                if stable(p):
                    best=min(best,len(set(p)))
                    assert len(set(zip(p,pred)))==len(set(p))
            assert best==len(set(pred))
    print(dict(totals))
run()
