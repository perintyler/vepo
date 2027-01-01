from reuse705 import *
from tiny704 import brute
from image_front import ImageFront
def tiny():
    rng=Random(7050)
    V=range(1,6)
    grid=[dict(zip(V,s)) for s in product([False,True],repeat=5)]
    def t():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    count=Counter()
    for _ in range(120):
        x=rng.choice(grid)
        B={r for r in [(t(),t()) for i in V] if valid(x,[r])}
        F=B|{(t(),t()) for i in range(4)}
        K=[(rng.randrange(4),(t(),t()),rng.randrange(1,4)) for i in range(8)]
        D={0:K[0][1]}
        opt={p for p,q,n in K}
        args=(x,B,F,D,K)
        a=Pair(*args)
        dag=Solver(*args)
        ix=Index(*args)
        w=Work()
        for m,expected in brute(a,opt,grid):
            got=dag.root.get(m,w) if dag.root else set()
            assert got==ix.query(m,w)=={(c,sum(1<<i for i in d)) for c,d in expected}
            count["queries"]+=1
            count["ties"]+=len(expected)>len({c for c,d in expected})
            count["no"]+=not got
    print('tiny',dict(count))
def wide(n):
    x=dict.fromkeys(range(1,2*n+1),False)
    F={(2*i+1,2*i+2) for i in range(n)}
    K=[(i,(i,TRUE),1+(i%2)) for i in x]
    args=(x,set(),F,{},K)
    dag=Solver(*args)
    q=Work()
    for j in range(n):
        # waive each expensive path in turn
        mask=1<<(2*j)
        v=dag.root.get(mask,q)
        assert len(v)==2
    print('wide',n,dag.work["nodes"],dict(q))
    try:ix=Index(*args)
    except OverflowError as exc:print("guard",str(exc))
    else:print("archive",len(ix.data),dict(ix.setup))
if __name__=='__main__':tiny();wide(8);wide(10)
