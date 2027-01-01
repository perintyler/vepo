from rank614 import *
from edge614 import maximize
from contextlib import redirect_stdout
from io import StringIO

def main():
    V=list(range(1,7))
    w=Work()
    costs=Work()
    rng=Random(614)
    cases=selected=0
    for k in range(180):
        def clause():return tuple(j*rng.choice([-1,1]) for j in rng.sample(V,rng.randint(1,4)))
        C=[r for r in (clause() for _ in range(9)) if max(r)>0]
        D={j:tuple(i*rng.choice([-1,1]) for i in rng.sample(V,2)) for j in range(6)}
        if k==0:
            C=[]
            D={j:(j+1,TRUE) for j in range(6)}
        F=set()
        for mask in range(64):
            def sign(t):
                return (abs(t)==TRUE or bool(mask>>(abs(t)-1)&1))==(t>0)
            if all(any(sign(t) for t in c) for c in C):
                F.add(frozenset(j for j in D if all(sign(t) for t in D[j])))
        with redirect_stdout(StringIO()):
            net,root=build(V,C,D,Work(),[0,4,40][k%3],1000000 if k%2 else -1)
        Q,A=project(V,C,D,Work(),True,16)
        for j in range(8):
            W={} if j==0 else {i:rng.randint(-3,3) for i in D}
            on={i for i in D if j and rng.randrange(7)==0}
            off={i for i in D if j and rng.randrange(7)==0}
            G={s:sum(W.get(i,0) for i in s) for s in F if on<=s and off.isdisjoint(s)}
            target=max(G.values(),default=None)
            want={s for s,v in G.items() if v==target}
            query=Query(net,root,w,W,on,off)
            assert query.best==target and query.total==len(want)
            try:v=maximize(Q+tuple((offset+t,) for t in on)+tuple((-offset-t,) for t in off),D,W,costs)
            except ValueError as e:
                if str(e)!='unsat':raise
                v=None
            assert v==target
            found=set()
            for i in range(query.total):
                s=frozenset(query.select(i))
                assert query.rank(s)==i
                found.add(s)
                selected+=1
                lift(V,C,D,s,w)
            assert found==want
            for t in range(64):
                S=frozenset(i for i in D if t>>i&1)
                assert (query.rank(S) is not None)==(S in want)
            cases+=1
    print('tiny',cases,selected,dict(w),dict(costs))
if __name__=='__main__':main()
