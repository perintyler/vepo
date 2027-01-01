"""Exhaust small panels with arbitrary keys, demands and many-to-one views."""
from historycorpusgroups_columns_control import menus,product
from historycorpusnumber_first_control import faithful,number


def compatible(ts,f,v):
    r=number(ts,f)
    return all(v[x]!=v[y] or r[x]==r[y] for x,_ in ts for y,_ in ts)


def labels(v,groups):
    return tuple(sum(1<<j for j,g in enumerate(groups) if i in g) for i in v)


def run(where,build=False):
    count=0
    for v in product(range(3),repeat=3):
        signatures=[[labels(v,g) for g in menus([1,2],m)] for m in range(3)]
        for f in product(range(3),repeat=3):
            for flags in product([False,True],repeat=3):
                ts=list(enumerate(flags))
                d={f[x] for x,b in ts if b}
                k=len(d)+bool(set(f)-d)
                ok=compatible(ts,f,v)
                for m,options in enumerate(signatures):
                    assert any(faithful(ts,f,r) for r in options)==(ok and k<=2**m)
                    count+=1
    print(count,"existence comparisons")
