"""Assign one old source per image and distinct children for all others."""
from itertools import product
from historymutual_raw_control import words


def aliases(u,f):
    direct={}
    edges=[]
    for x in dict.fromkeys(u):
        y=f[x]
        if y not in direct.values():
            direct[x]=y
        else:
            direct[x]=100+len(edges)
            edges.append((direct[x],y))
    actual=[direct[x] for x in u]
    assert len(set(actual))==len(set(u))
    assert set(f.values())<=set(actual)
    assert len(edges)==len(set(u))-len(set(f.values()))
    return actual,edges


def assignments():
    for u in words:
        names=sorted(set(u))
        for vals in product(range(3),repeat=len(names)):
            if len(set(vals))>1:
                f=dict(zip(names,vals,strict=True))
                yield [f[x] for x in u],*aliases(u,f)


def run(where,build=False):
    count=0
    for old,v,e in assignments():
        assert [dict(e).get(x,x) for x in v]==old
        count+=1
    print(count,"injective assignments using the exact excess number of IDs")
