from unite677 import *
def direct(a,z,S):
    if any(z[i]!=a.x[i] for i in S):return False
    for masks in a.reference.values():
        for m in masks:
            y=toggle(z,m)
            if not valid(y,a.F):return False
            for d in (a.D,a.prices):
                if any(j in (labels(z,d)^labels(y,d)) and not scope(q)<=S for j,q in d.items()):return False
    return True
def test():
    V={1,2,3,4}
    rng=Random(677)
    def term():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    states=[dict(zip(sorted(V),b)) for b in product([False,True],repeat=4)]
    total=positive=cases=0
    for turn in range(120):
        x=rng.choice(states)
        F={tuple(i*rng.choice([1,-1]) for i in rng.sample(sorted(V),2)) for j in range(4)}
        D={i:(term(),term()) for i in range(2)}
        K=[(rng.randrange(3),(term(),term()),rng.randrange(1,6)) for j in range(5)]
        if turn==0:x={i:False for i in V};F={(1,)};D={};K=[('p',(1,),1)]
        if not plans(x,F,D,K):continue
        a=Problem(x,F,D,K)
        M,_,w=classify(a,V)
        P,N,C,_=predicates(a,set(),a.must,M,w)
        good=[S for y in states if a.must<=(S:={i for i in y if y[i]}) and not a.bad(S)]
        for z in states:
            allowed=valid(z,P|N|C)
            assert allowed==any(direct(a,z,S) for S in good)
            if allowed:assert plans(z,F,D,K)==a.reference
            total+=1
            positive+=allowed
        cases+=1
    print("tiny",cases,total,positive)
if __name__=='__main__':test()
