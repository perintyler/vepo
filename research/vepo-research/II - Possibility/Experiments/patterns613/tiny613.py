from auto613 import *
from contextlib import redirect_stdout
from io import StringIO
from normal613 import counter
from subs612 import project as physical

def sign(t,x):return x[abs(t)]==(t>0)
def valid(C,x):return all(any(sign(t,x) for t in c) for c in C)
def labels(D,x):return {j for j in D if all(sign(t,x) for t in D[j])}
def extend(A,x):
    x=dict(x)
    for i,pos in reversed(A):
        x[i]=any(all(not sign(t,x) for t in c if t!=i) for c in pos)
    return x

def test(V,C,D,w,limit):
    witnesses=[]
    for bits in range(1<<len(V)):
        x={j:bool(bits>>(j-1)&1) for j in V}
        x[TRUE]=True
        w.charge('physical',len(C)+len(D))
        if valid(C,x):witnesses.append(labels(D,x))
    assert witnesses
    exact_set={tuple(sorted(S)) for S in witnesses}
    U={offset+j for j in D}
    results=[]
    for exact in [False,True]:
        Q,A=project(V,C,D,w,exact,limit)
        hidden=sorted({abs(t) for r in Q for t in r if abs(t)<offset})
        answers=set()
        for m in range(1<<len(D)):
            S={j for j in D if m>>j&1}
            ok=any(S==s if exact else S<=s for s in witnesses)
            x={offset+j:j in S for j in D}
            x[TRUE]=True
            for h in range(1<<len(hidden)):
                w.charge('models',1)
                x.update({i:bool(h>>j&1) for j,i in enumerate(hidden)})
                if valid(Q,x):
                    assert ok
                    y=extend(A,x)
                    assert valid(C,y)
                    assert (S==labels(D,y) if exact else S<=labels(D,y))
                    answers.add(tuple(sorted(S)))
                    break
            else:assert not ok
        if exact:assert answers==exact_set
        n=len(answers)
        assert n==counter(Q,U,w)
        for cutoff in [1000000,-1]:
            with redirect_stdout(StringIO()):
                f=fiber(U|set(hidden),list(Q),{j:(offset+j,TRUE) for j in D},True,w,cutoff,limit==0)
            assert f==n
        results.append(n)
    return results

def main():
    rng=Random(613)
    V=list(range(1,7))
    w=Work()
    for k in range(180):
        def clause():
            return tuple(i*rng.choice([-1,1]) for i in rng.sample(V,rng.randrange(1,5)))
        C=[r for r in (clause() for _ in range(11)) if max(r)>0]
        D={j:tuple(i*rng.choice([-1,1]) for i in rng.sample(V,2)) for j in range(5)}
        test(V,C,D,w,[0,4,400][k%3])
    for C,D,n in [([],{j:(1 if j<3 else -1,TRUE) for j in range(6)},[15,2]),
                  ([],{j:(1 if j<3 else TRUE,TRUE) for j in range(6)},[64,2]),
                  ([],{j:(j+1,TRUE) for j in range(6)},[64,64])]:
        assert test(V,C,D,w,4)==n
    print('tiny',dict(w))
    V,C,D,L,N=inputs()
    w=Work()
    exact,archive=project(V,C,D,w,True,40)
    req,original=physical(V,C,D,w)
    tests=[L,N,set()]
    for _ in range(64):
        S=set()
        for j in rng.sample(sorted(D),len(D)):
            if rng.random()<.06:S.add(j)
        tests.append(S)
    for S in tests:
        w.charge('greedy',len(req))
        for c in sorted(req):
            if S.issuperset(c):S.remove(c[-1])
        x=extend(original,{TRUE:True}|{offset+j:j in S for j in D})
        assert valid(C,x) and S<=labels(D,x)
        observed=labels(D,x)
        x.update({offset+j:j in observed for j in D})
        assert valid(exact,x)
        y=extend(archive,x)
        assert valid(C,y) and labels(D,y)==observed
        w.charge('probe',2*len(C)+len(exact)+3*len(D))
    print('physical',len(tests),dict(w))
if __name__=='__main__':main()
