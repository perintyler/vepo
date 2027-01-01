from dual631 import *
from verify631 import synth,pack,evaluate,certify
from tiny630 import front
from contextlib import redirect_stdout
from io import StringIO
def oracle(F,G,o,W):
    X,Y=front(F,o),front(G,o)
    def price(a,b):return sum(W[t] for t in bits(a^b))
    dist={a:min(price(a,b) for b in Y) for a in X}
    w=Work()
    def split(Z,t):
        for h in [True,False]:
            R={x for x in Z if bool(x&t)==h}
            if R:yield R
    def tree(i,R,S):
        w.charge('calls',1,100000)
        if i==len(o):
            a,=R
            b,=S
            return price(a,b)-dist[a]
        return max(min(tree(i+1,A,B) for B in split(S,o[i])) for A in split(R,o[i]))
    g=tree(0,X,Y)
    x,y=[bdd(M,o,W,Work())[:2] for M in (F,G)]
    target,guards,policy=synth(o,x,y,W,Work())
    result=game(o,x,y,W,target,Work())
    assert g==result[0]
    for flag in [True,False]:audit_game(o,x,y,W,target,result,flag)
    with redirect_stdout(StringIO()):
        program=pack(o,x,y,guards,policy,Work())
        assert certify(o,x,y,W,target,program,Work())==len(X)
    for a in X:
        b,visits=evaluate(o,a,program)
        assert b==min(Y,key=lambda z:(price(a,z),tuple(bool(t&z) for t in o)))
    return g,w['calls']
if __name__=='__main__':
    o=[1,2,4,8]
    W={t:1 for t in o}
    print("sol",oracle([6,11],[3,5,6,9],o,W))
    print("free",oracle([],[],o,W))
    rng=Random(631)
    stats=Counter()
    calls=0
    for i in range(160):
        n=rng.randrange(2,8)
        o=[1<<k for k in range(n)]
        rng.shuffle(o)
        W={t:rng.randint(1,8) for t in o}
        def rows():return {sum(rng.sample(o,rng.randint(2,min(n,4)))) for _ in range(rng.randrange(12))}
        F=rows()
        g,c=oracle(sorted(F),sorted(F|rows()),o,W)
        stats[g]+=1
        calls+=c
    print("tiny",calls,stats)
