from family684 import *
import io
from contextlib import redirect_stdout
def test():
    a,cube=source()
    x,edits=canonical(a)
    free={i for i,_ in cube.readers}
    ans=visible(a,x,free,edits)
    for mode in ['weak','hard','all']:
        assert lower(a,free,mode)==ans
    paid=set().union(*(d for masks in ans.values() for d in masks))
    private={j for i,j in cube.readers}
    assert paid.isdisjoint(private) and len(private)==515
    assert len(set().union(*ans.values()))==len(edits)==3
    rng=Random(684)
    work=Work()
    counts=[]
    for rank in [0,1,cube.size-1]+[rng.randrange(cube.size) for _ in range(10)]:
        u=cube.select(rank)
        h=toggle(x,{i for i in free if a.x[i]!=u[i]})
        other=Pair(u,a.B,a.F,a.D,a.K)
        truthset={c:{frozenset(d^other.input) for d in out} for c,out in ans.items()}
        assert other.images()==truthset==direct(other,h)
        assert valid(h,a.B) and labels(h,a.obs)==other.input
        counts.append((len(labels(u,a.D)),len(other.input)))
        for k,n in other.w.items():work.charge(k,n)
    print("sample",counts,dict(work))
def tiny():
    rng=Random(6840)
    V={1,2,3,4}
    def term():return rng.choice([*V,*(-i for i in V),TRUE])
    total=upper=equal=success=0
    for _ in range(240):
        x={i:rng.choice([True,False]) for i in V}
        B=set()
        F={tuple(term() for j in range(2)) for i in range(4)}
        K=[(rng.randrange(2),(term(),term()),rng.randrange(1,7)) for i in range(5)]
        D={0:K[0][1]}
        a=Pair(x,B,F,D,K)
        if not a.plans:continue
        free={rng.choice(sorted(V))}
        selected=[]
        for c,node in a.plans.items():
            for j in range(node.count):
                u,y,o=a.witness(c,j)
                selected.append((c,frozenset(i for i in V if u[i]!=y[i])))
        total+=1
        try:ans=visible(a,x,free,selected)
        except AssertionError:continue
        upper+=1
        with redirect_stdout(io.StringIO()):lowered=lower(a,free,'weak')
        if lowered!=ans:continue
        equal+=1
        for z in [x,toggle(x,free)]:
            b=Pair(z,B,F,D,K)
            assert b.images()=={c:{frozenset(d^b.input) for d in out} for c,out in ans.items()}
            success+=bool(not valid(z,F))
    print('tiny',total,upper,equal,success)
if __name__=='__main__':tiny();test()
