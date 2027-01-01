from project612 import *

def tiny():
    w=Work()
    square=[(-1,-2,-3)]
    D={i:(i,i+3) for i in range(1,4)}
    V=range(1,7)
    for c,answer in [(square,{(1,2,3)}),([],set())]:
        Q,A=project(V,c,D,w)
        assert minimal(Q,w)==answer
        for j in D:verify(A,D.keys()-{j},c,D,w)
    rng=Random(612)
    hist=Counter()
    for k in range(600):
        size=2 if k<300 else 4
        C=[tuple(i*rng.choice([-1,1]) for i in rng.sample(list(V),rng.randint(1,size))) for _ in range(10)]
        D={j:tuple(i*rng.choice([-1,1]) for i in rng.sample(list(V),2)) for j in range(5)}
        Q,A=project(V,C,D,w)
        M=minimal(Q,w)
        hist[size,max(map(len,M),default=0)]+=1
        if size==2:assert all(len(c)<=2 for c in M)
        models=[]
        for x in range(64):
            def sign(t):return (x>>(abs(t)-1)&1)==(t>0)
            w.charge('truth',len(C)+len(D))
            if all(any(sign(t) for t in c) for c in C):
                models.append({j for j in D if all(sign(t) for t in D[j])})
        for y in range(32):
            S={j for j in D if y>>j&1}
            yes=any(S<=a for a in models)
            assert yes==(not any(set(c)<=S for c in M))
            if yes:verify(A,S,C,D,w)
            w.charge('queries',1)
    print('tiny',sorted(hist.items()),dict(w))
if __name__=='__main__':tiny()
