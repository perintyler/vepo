"""Compare compiled choices against every fitting assignment on small labels."""
from historyobligationcompile_graph_control import display,extract,preamble,execute,literal_eval,product
from historyobligations_graph_control import models


def run(where,build=False):
    alphabet=[(0,0),(2,1),(1,0),(1,1),(10,0),(11,1)]
    groups=[[],[()],[((0,0),(2,1))],[((2,0),(1,0),(0,1)),((0,0),(1,0),(1,1))]]
    groups.extend([t] for t in product(alphabet,repeat=2))
    cases=list(product(groups,[1,2,3,4]))
    cap=(1,2,(1,2))
    accepted=0
    for i in range(0,len(cases),40):
        chunk=cases[i:i+40]
        script=preamble+"""def output (raw : List (List Item)) (n : Nat) : IO Unit := do
  let ts := pack raw
  let dst : Cap Nat := ⟨1,2,fun k => k+1⟩
  IO.println ((Compile.test ts (tag n) aliasKey dst).toNat,
    (List.range n).map (policy ts (tag n) aliasKey))
#eval do
"""
        for ts,n in chunk:
            script+=f"  output {display(ts)} {n}\n"
        for (ts,n),line in zip(chunk,execute(where,script),strict=True):
            starts,arcs=extract(ts,n)
            edges=[(s,k if k<10 else None,b,v) for s,k,b,v in arcs]
            solutions=list(models(n,edges,starts,cap))
            bit,rows=literal_eval(line)
            assert bool(bit)==bool(solutions)
            if bit:
                assert tuple(map(set,rows)) in solutions
                assert all(set(row)==set.intersection(*(sol[j] for sol in solutions))
                           for j,row in enumerate(rows))
                accepted+=1
    assert 0<accepted<len(cases)
    print(len(cases),"tests,",accepted,"least policies")
