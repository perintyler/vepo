"""Append a vertex with every parent subset. Test all words up to length four."""
from historybranchbias_lists_control import choices,append,branches,product,view,favors


def run(where,build=False):
    count=0
    for n in range(3):
        bits=list(product([False,True],repeat=n))
        old=[branches(n,s) for s in bits]
        for length in range(4):
            for w in product(range(n+2),repeat=length):
                assert all(view(g,w)==view(old[0],w) for g in old)
        for p in choices(n):
            f=n+2
            graphs=[append(n,h,p) for h in old]
            for length in range(5):
                for w in product(range(n+3),repeat=length):
                    rows=[view(h,w) for h in graphs]
                    assert all(r[0]==rows[0][0] for r in rows)
                    if not favors(p):
                        assert all(r==rows[0] for r in rows)
                    count+=1
            if favors(p):
                for g,s in zip(graphs,bits,strict=True):
                    assert tuple(view(g,[i,0,f,f])[1] for i in range(2,n+2))==s
    print(count,"single append word comparisons")
