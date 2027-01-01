from move703 import *
from tiny702 import brute
def test():
    rng=Random(7030)
    V=range(1,6)
    grid=[dict(zip(V,s)) for s in product([False,True],repeat=5)]
    def t():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    tally=Counter()
    for seed in range(160):
        x=rng.choice(grid)
        B={r for r in [(t(),t()) for i in range(2)] if valid(x,[r])}
        F=B|{(t(),t()) for i in range(3)}|{(rng.choice(list(x)),)}
        K=[(rng.randrange(3),(i,TRUE),rng.randrange(1,4)) for i in V]
        K.extend((rng.randrange(3),(t(),t()),rng.randrange(1,4)) for _ in range(3))
        D={0:K[-1][1]}
        a=Pair(x,B,F,D,K)
        ans=candidates(a)
        assert ans.keys()==brute(x,B,F,D,K,grid)
        tally['solve']+=1
        if not ans:continue
        w=Work()
        chosen,c=discover(a,ans,w)
        tally['feasible']+=1
        if not chosen:continue
        tally['solve']+=1
        if not check(a,ans,chosen,w):
            tally['fail']+=1
            continue
        tally['success']+=1
        for s in product([False,True],repeat=len(chosen)):
            g={i for i,t in zip(chosen,s) if t}
            z=toggle(x,g)
            assert predict(a,ans,chosen,g)==brute(z,B,F,D,K,grid)
            tally['images']+=1
    print('tiny',dict(tally))
def controls():
    for path,gate in [(False,False),(True,False),(True,True)]:
        x={1:True,2:True,3:True}
        K=[(0 if path else i,(i,3 if gate else TRUE),1) for i in (1,2)]
        F={(1,),(2,),(3,)}
        a=Pair(x,set(),F,{},K)
        ans=candidates(a)
        w=Work()
        chosen,c=discover(a,ans,w)
        assert len(chosen)==(1 if gate else 2) and check(a,ans,chosen,w)
        z=toggle(x,{1,2})
        effects=ImageFront(z,set(),F,{},K).effects()
        assert next(iter(effects))[0]==(1 if path else 2,2,1 if gate else 2)
        print('joint',path,gate,chosen,list(effects))
if __name__=='__main__':test();controls()
