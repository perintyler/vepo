"""Replay selected packet traces with an independent graph observer."""
from ast import literal_eval
from itertools import combinations
from forkplan_controls import execute
from ranked_depth_control import minimum
from ranked_shape_control import graph, answer


pre="""def demo (ids : Word) (b : Nat) (xs : Word) (e t i : Nat) (mask : List Bool) : IO Unit := do
  let (y,log) := inspectPlan ids b xs e t i mask
  let data := log.map fun (p,v) => (p.target,p.inputs,edges p,(v.map Bool.toNat).getD 2)
  IO.println (y,data)
"""


def call(ids,b,xs,e,t,i,mask):
    return f"  demo {ids} {b} {xs} {e} {t} {i} {str(mask).lower()}\n"


def inspect(line,ids,b,xs,e,t,i,mask,extra=()):
    y,data=literal_eval(line)
    assert y==i and len(data)<=minimum(ids,xs)+e
    active=list(xs)
    for j,(target,(tips,(edges,bit))) in enumerate(data):
        lo=max(t,b)+7*j
        sources={a for a,_ in edges}
        assert sources==set(range(lo,lo+len(sources))) and len(sources)<=7
        assert set(tips)<=sources and len(set(tips))==2
        assert all(a>c and (c in sources or c in ids) for a,c in edges)
        def read(g):
            r=answer(g+edges,tips)
            return int(bool(r and r[1]==target))
        correct=read(graph(ids,b,i))
        for g in extra:
            assert read(g)==correct
        if j<len(mask) and mask[j]:
            assert bit==2
        else:
            assert bit==correct
            active=[x for x in active if read(graph(ids,b,x))==bit]
    assert active==[i]
    return len(data)


def run(where,build=False):
    cases=[]
    for ids,xs in [([1,4],[0,2,3,5]),([2,4],[0,1,3,5]),([0,1],[5,3,2,4])]:
        for i in xs:
            for e in range(3):
                k=minimum(ids,xs)+e
                for lost in combinations(range(k),e):
                    cases.append((ids,5,xs,e,0,i,[j in lost for j in range(k)]))
    cases.append(([1,2],5,[5],4,100,5,[True]*4))
    src=pre+"#eval do\n"+"".join(call(*c) for c in cases)
    out=execute(where,src)
    n=sum(inspect(line,*c) for line,c in zip(out,cases,strict=True))
    print(len(cases),"traces,",n,"packets rescored under marked losses")
