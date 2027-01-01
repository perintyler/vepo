from main711 import *
from learn702 import *
from lower703 import Lower
from tiny704 import brute
def check(args):
    x,B,F,D,K=args
    ix=Solver(*args)
    z=Map(range(len(K)))
    root=z.compile(ix.root)
    w=Work()
    for subset in [set(),set(sorted({p for p,t,n in K})[::2])]:
        q=Query(z,root,K,subset)
        numeric=Lower(*args,set(),subset)
        expected=numeric.effects()
        assert q.counts==dict(Counter(c for c,d in expected))
        for c,n in q.counts.items():
            for j in range(n):
                d=q.select(c,j)
                assert (c,d) in expected and q.rank(c,d)==j
            for bad in [-1,n,False]:
                try:q.select(c,bad)
                except ValueError:pass
                else:raise AssertionError
        merge(w,q.w)
    return w
def tiny():
    rng=Random(7110)
    V=range(1,6)
    grid=[dict(zip(V,s)) for s in product([False,True],repeat=5)]
    def t():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    tally=Counter()
    for _ in range(240):
        x=rng.choice(grid)
        B={r for r in [(t(),t()) for i in V] if valid(x,[r])}
        F=B|{(t(),t()) for i in range(4)}
        K=[(rng.randrange(3),(t(),t()),rng.randrange(1,4)) for j in range(9)]
        D={0:K[0][1]}
        a=Pair(x,B,F,D,K)
        ix=Solver(x,B,F,D,K)
        z=Map(rng.sample(range(len(K)),len(K)))
        root=z.compile(ix.root)
        paths={p for p,q,n in K}
        for m,expected in brute(a,paths,grid):
            paid={p for j,p in enumerate(sorted(paths)) if m>>j&1}
            q=Query(z,root,K,paid)
            assert q.counts==dict(Counter(c for c,d in expected))
            for c,d in expected:
                assert q.select(c,q.rank(c,d))==d
            tally["queries"]+=1
            tally["ties"]+=len(expected)>len(q.counts)
            tally["unsat"]+=not expected
    print("tiny",dict(tally))
def shared():
    x={1:False,2:False,3:False}
    K=[("p",(1,TRUE),1),("q",(2,TRUE),1),("q",(3,TRUE),1)]
    print('shared',dict(check((x,set(),{(1,2),(3,)},{},K))))
if __name__=='__main__':tiny()

