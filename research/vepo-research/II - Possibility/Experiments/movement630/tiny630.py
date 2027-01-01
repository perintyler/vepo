from proof630 import *
def front(F,o):
    L={s for s in range(1<<len(o)) if all(e&~s for e in F)}
    return {s for s in L if all(s|t not in L for t in o if not s&t)}
def check(F,G,o,W):
    X,Y=front(F,o),front(G,o)
    x,y=[bdd(M,o,W,Work())[:2] for M in (F,G)]
    assert simultaneous(o,x,y,W,Work())==(len(X&Y),sum(not b&~a for a in X for b in Y))
    for R,S,p,q,mode in [(X,Y,x,y,0),(X,Y,x,y,1),(Y,X,y,x,0),(Y,X,y,x,2)]:
        H,get,clear=profile(o,p,q,W,mode,Work())
        groups=defaultdict(set)
        for a in R:
            cost=min((sum(W[t] for t in bits(a^b)) for b in S if (mode!=1 or not b&~a) and (mode!=2 or not a&~b)),default=-1)
            groups[cost].add(a)
        assert H==Counter({k:len(v) for k,v in groups.items()})
        for k,n in H.items():assert {get(k,i) for i in range(n)}==groups[k]
        clear()
    return len(X)*len(Y)
if __name__=="__main__":
    print("sol",check([7],[7,3],[1,2,4],{1:1,2:1,4:1}))
    rng=Random(630)
    cnt=0
    for _ in range(200):
        n=rng.randrange(2,9)
        o=[1<<i for i in range(n)]
        rng.shuffle(o)
        W={t:rng.randint(1,12) for t in o}
        def edges():return {sum(rng.sample(o,rng.randint(2,min(n,4)))) for _ in range(rng.randrange(12))}
        F=edges()
        cnt+=check(sorted(F),sorted(F|edges()),o,W)
    print("pairs",cnt)
    for n in [4,24]:
        W={1<<i:1 for i in range(n*2)}
        O=list(W)
        F=[(1<<i)|(1<<(n+i)) for i in range(n)]
        for order in [O,[b for r in F for b in bits(r)]]:
            w=Work()
            try:
                x=bdd(F,order,W,w)[:2]
                H,get,clear=profile(order,x,x,W,0,w)
                assert H==Counter({0:1<<n})
                print('matching',n,H,dict(w))
                clear()
            except OverflowError as e:print('limit',n,e,dict(w))
