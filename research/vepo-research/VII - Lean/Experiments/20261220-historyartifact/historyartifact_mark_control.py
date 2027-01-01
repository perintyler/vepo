"""Validate printed graph packets by membership and an independent topological sort."""
from ast import literal_eval
from graphlib import TopologicalSorter
from historyartifact_controls import execute
from walk_local_control import distances


def packets(where,cases):
    src="""def out (m n : Nat) (t s : List Word) : IO Unit := do
  match run m n t s with
  | none => IO.println "[]"
  | some p =>
    IO.println [p.ids.length,p.bound,p.source,p.dest]
    IO.println p.ids
    IO.println p.high
    IO.println p.low
#eval do
"""
    it=iter(map(literal_eval,execute(where,src+"".join(
        f"  out {m} {n} {t} {s}\n" for m,n,t,s in cases))))
    for _ in cases:
        info=next(it)
        if not info:
            yield None
            continue
        k,b,x,y=info
        ids,h,g=next(it),next(it),next(it)
        assert len(ids)==len(set(ids))==k>=2 and x not in ids and y not in ids
        assert all(0<=i<b for i in ids+[x,y])
        assert set(g)<set(h) and set(h)-set(g)=={(x,y)}
        order=TopologicalSorter()
        for i,j in h:
            assert min(i,j)>=0 and max(i,j)<b
            order.add(i,j)
        assert len(list(order.static_order()))<=b
        yield ids,h,g
    assert not list(it)


def run(where,build=False):
    w=[91,91,7]
    (ids,h,g),=packets(where,[(0,0,[[0,1]],[w])])
    assert ids==[91,7] and distances(h,91)[7]==distances(g,91)[7]==13
    print("two exposed sites, sparse ranks",ids,"largest endpoint",max(max(e) for e in h))
