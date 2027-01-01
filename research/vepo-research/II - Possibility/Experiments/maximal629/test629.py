from probe629 import *
def tiny():
    rng=Random(629)
    cnt=0
    for k in range(300):
        n=rng.randint(2,10)
        U=(1<<n)-1
        F=tuple(sorted({sum(rng.sample(list(bits(U)),rng.randint(1,min(n,5)))) for _ in range(rng.randrange(20))}))
        d,u=compile629(U,F,Work())
        sat={x for x in range(U+1) if all(e&~x for e in F)}
        L={x for x in sat if all(x|t not in sat for t in bits(U^x))}
        for W in [Counter(),{t:rng.randint(-2,2) for t in bits(U)}]:
            score,num,get,index=d.query(u,W)
            prices={x:sum(W[t] for t in bits(x)) for x in L}
            assert score==max(prices.values())
            out={x for x in L if prices[x]==score}
            assert num==len(out) and out=={get(i) for i in range(num)}
            for x in range(U+1):
                idx=index(x)
                if x in out:assert idx!=None and get(idx)==x
                else:assert idx==None
            assert bdd(F,list(bits(U)),W,Work())==(len(L),score,num)
            cnt+=num
    print('tiny',k+1,cnt)
def matching(n):
    U=(1<<(2*n))-1
    F=tuple((1<<i)|(1<<(i+n)) for i in range(n))
    w=Work()
    d,u=compile629(U,F,w)
    assert d.query(u,{})[1]==1<<n
    print('matching',n,dict(w))
    for typ,o in [('adjacent',[t for e in F for t in bits(e)]),('split',list(bits(U)))]:
        w=Work()
        try:print('order',n,typ,bdd(F,o,Counter(),w))
        except OverflowError as exc:print('limit',n,typ,exc)
        finally:print(dict(w))
if __name__=='__main__':
    tiny()
    for n in [6,24,80]:matching(n)
    z=Data("ground")
    check(z,False)
    check(z,True,False)
