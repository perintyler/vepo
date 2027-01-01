"""Check ordinal closure on every interval of three-vertex directed acyclic graphs."""
from itertools import product
from walk_local_control import distances
from range_controls import execute


def families(edges):
    for flags in product((0,1,2),repeat=len(edges)):
        lo=[e for e,x in zip(edges,flags) if x==2]
        optional=[e for e,x in zip(edges,flags) if x==1]
        worlds=[lo+[e for e,t in zip(optional,mask) if t]
                for mask in product((0,1),repeat=len(optional))]
        yield lo,lo+optional,worlds


def run(where,build=False):
    true=cases=0
    src=[]
    for lo,hi,fam in families([(1,0),(2,0),(2,1)]):
        for x in range(3):
            base=distances(lo,x)
            v=all(distances(g,x)==base for g in fam)
            true+=v
            ds=sorted(base.items())
            src.append(f"example : robustSheet {lo} {hi} {x} {ds} = {str(v).lower()} := by decide +kernel")
            cases+=1
    assert not execute(where,"\n".join(src))
    print(cases,"kernel interval checks,",true,"stable distances")
