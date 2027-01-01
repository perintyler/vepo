"""Distinguish disjoint cones from immediate absence of a common parent."""
from itertools import product
from forkclass_controls import execute
from range_order_control import answer


def run(where,build=False):
    ids=[1,3]
    extras=[(1,0),(3,2),(2,0),(0,2),(3,3),(2,1),(0,3)]
    src="""def emptyCheck (es : Edges) : IO Unit := do
  IO.println (recognize [1,3] es 4 4)
  IO.println (distinguish [1,3] es 4 4)
#eval do
"""
    expected=[]
    for bits in product([0,1],repeat=len(extras)):
        es=[e for e,b in zip(extras,bits) if b]
        ok=answer(es,ids) is None
        src+=f"  emptyCheck {es}\n"
        expected.extend(["true","none"] if ok else ["false","(some [1, 3])"])
    assert execute(where,src)==expected
    g=[(1,0),(3,2),(2,0)]
    assert answer(g,ids)==(3,0)
    print("128 reachability cases,",expected.count("true"),"disjoint, indirect meeting at 0")
