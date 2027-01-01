from nearest639 import *
from random import Random
def actual(dag,roots,x):
    return {s for s,u in roots.items() if visit(dag,x,u)}
def tiny():
    rng=Random(639)
    A=[(1,),(-1,),(2,),(-2,),(1,2),(1,-2),(-1,2),(-1,-2)]
    R=[(i*s,) for i in range(1,5) for s in [-1,1]]
    def row():
        return tuple(rng.choice([-1,1])*t for t in rng.sample([1,2,3,4],rng.randint(1,4)))
    def cases():
        for c,d in combinations(A,2):
            for r,h in product(A,A):
                yield [1,2],[r],[c,d],{1:h}
        for _ in range(500):
            yield [1,2,3,4],[row() for _ in range(3)],sorted(set(row() for _ in range(3))),{1:row(),2:row()}
    w=Work()
    dag,roots=family([1,2],[],[(1,),(-1,2)],{},[],w,True)
    assert actual(dag,roots,{1:False,2:False})=={frozenset([1,2])}
    n=hits=ties=beyond=0
    for V,C,G,D in cases():
        n+=1
        dag,roots=family(V,C,G,D,[],w,True)
        X=[dict(zip(V,row)) for row in product([False,True],repeat=len(V))]
        for x in X:
            if not valid(x,C):continue
            edits={frozenset(i for i in V if x[i]!=y[i]) for y in X if valid(y,C+G) and labels(x,D)==labels(y,D)}
            k=min(map(len,transversal([c for c in G if not valid(x,[c])],w)))
            d=min(map(len,edits),default=k+2)
            expect={s for s in edits if len(s)==d and d<=k+1}
            assert actual(dag,roots,x)==expect
            hits+=bool(expect)
            ties+=len(expect)>1
            beyond+=bool(edits) and not expect
    print("tiny",n,hits,ties,beyond,dict(w))

def probes():
    from ast import literal_eval
    lines=(Path(__file__).parent.parent/'repair638'/'double.log').read_text().splitlines()
    laws=guards()
    for pair,V,C,E,D,M in formulas():
        G=laws[pair]
        if not G:continue
        for j,F in enumerate([C,C+E]):
            seq,f=search(F,D,G,Work())
            dag,roots=family(V,F,G,D,seq,Work())
            ix=next(i for i,l in enumerate(lines) if l.startswith('sharp %d %d %d True'%(*pair,j)))
            expect=int(lines[ix-1].split(') ')[1].split()[0])
            pins=set(literal_eval('['+lines[ix-1].split(' [')[-1]))
            w=Work()
            def check(x):
                assert valid(x,F)
                results=actual(dag,roots,x)
                d,=set(map(len,results))
                for s in results:
                    y=toggle(x,s)
                    w.charge('audit',len(F)+len(G)+2*len(D))
                    assert valid(y,F+G) and labels(y,D)==labels(x,D)
                return d,len(results)
            d,n=check({i:i in pins for i in V})
            assert d==expect
            print('witness',*pair,j,d,n)
            for c,P in seq:
                if len(P)!=2:continue
                x=model(V,F,c,M,w)
                y=apply(x,seq)
                print('probe',*pair,j,sum(x[i]!=y[i] for i in V),check(x),dict(w))
if __name__=='__main__':
    tiny()
    probes()
