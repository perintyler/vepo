"""Compare direct classification with the earlier history comparator."""
from itertools import product
from forkclass_controls import execute
from range_order_control import answer


def run(where,build=False):
    src="""def reference (ids : Word) (es : Edges) (b : Nat) (xs : Word) : IO Unit := do
  IO.println (classify ids es b xs)
  IO.println (xs.filter (fun i => (WalkLayers.compare es (graph ids b i) ids).isNone))
#eval do
"""
    extras=[(1,0),(3,0),(1,2),(3,2),(0,3),(2,2)]
    results=[]
    for bits in product([0,1],repeat=len(extras)):
        es=[p for p,v in zip(extras,bits) if v]
        src+=f"  reference [1,3] {es} 4 [0,2,4]\n"
        actual=[i for i in [0,2,4] if all(answer(es,[x]+[y]*(n-1))==
                (None if i==4 else (n,i)) for n in range(2,6) for x,y in [(1,3),(3,1)])]
        results+=[str(actual)]*2
    src+="""
  IO.println (classify [1,1,3] [(1,2),(3,2)] 4 [2])
  IO.println (classify [1,1] [(1,2)] 4 [2])
  IO.println (classify [1,3] [(1,2),(3,2)] 4 [2,2])
  IO.println (classify [1,3] [(1,2),(3,2)] 4 [1])
  IO.println (classify [1,3] [(1,2),(3,2)] 3 [2])
"""
    results+=["[2]","[]","[]","[]","[]"]
    header,body=src.split("#eval do\n")
    lines=body.splitlines()
    out=[]
    for j in range(0,len(lines),16):
        out.extend(execute(where,header+"#eval do\n"+"\n".join(lines[j:j+16])+"\n"))
    assert results==out
    print("192 model comparisons, five domain checks,",results[:-5].count("[]")//2,"unlisted histories")
