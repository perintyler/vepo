from merge621 import *
import choice621c as policy
from itertools import product
import choice621,input621
from residual_search import search
def test():
    rng=Random(621)
    stats=Counter()
    for z in range(120):
        n=1+z%8
        V=set(range(1,n+1))
        lit=sorted(V)+[-i for i in sorted(V)]+[TRUE,-TRUE]
        hard=[tuple(rng.choices(lit,k=rng.randint(1,3))) for i in range(rng.randrange(2*n+1))]
        pairs=[tuple(rng.choices(lit,k=2)) for i in range(12)]
        price=[rng.randrange(-6,7) for _ in pairs]
        values={}
        for bits in product((False,True),repeat=n):
            def val(t):return (abs(t)==TRUE or bits[abs(t)-1])==(t>0)
            if all(any(map(val,c)) for c in hard):
                values[bits]=sum(w for c,w in zip(pairs,price) if all(map(val,c)))
        for lib in [choice621,policy]:
            for cut in [0,3,n]:
                install(cut)
                if lib is choice621:lib.bundle=pack(14)
                lib.layout=layout(cut)
                try:obj,x=lib.optimize(V,hard,pairs,price,Work())
                except Infeasible:
                    assert not values
                    stats['infeasible']+=1
                    continue
                assert obj==values[tuple(x[i] for i in sorted(V))]==max(values.values())
                stats['optimal']+=1
    d=wb.Diagram(1,Work())
    a=d.make(1,wb.ZERO,(1,1))
    b=d.make(1,(1,1),wb.ZERO)
    assert search(d.nodes,[a,a,b],[1],1,Work())==(2,{1:True})
    assert search(d.nodes,[a,b,b],[1],1,Work())==(2,{1:False})
    rows=[line.split() for name in ['merge','pack'] for line in Path(__file__).with_name(name+'.log').read_text().splitlines() if line.startswith('model base ')]
    assert len(rows)==5 and len({row[3] for row in rows})==1
    print('oracle',stats,'models',len(rows),len({row[-1] for row in rows}))
if __name__=='__main__':test()
