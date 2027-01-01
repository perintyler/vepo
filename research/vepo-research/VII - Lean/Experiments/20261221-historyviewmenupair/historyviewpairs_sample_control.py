"""Compare the Lean sample with independent checks of ordered menu pairs."""
from historyviewpairs_controls import execute
from historyviewmenus_catalog_control import product,subsets,literal_eval,partitions,model,view,adequate


def checkpairs(rows,menus,limited):
    assert len(rows)==16
    for m,chosen in enumerate(rows):
        keys=[p for p in menus if not limited or
              all(p.count(p[x])==1 for x in range(4) if m>>x&1)]
        assert keys and len(set(chosen))==len(chosen)
        for xs in subsets(4):
            valid=all(adequate(xs,f,g,m) for f,g in product(keys,repeat=2))
            assert valid==(set(chosen)<=set(xs)),(m,xs,chosen)
    print("Ordered pairs from",len(menus),"partitions, limited",limited,"256 decisions")


def runpair(where,joint,graphs=None,order=None):
    if graphs is None:
        graphs,order=[model(2,i) for i in range(4)],list(range(6))
    menus=partitions(graphs,order,joint)
    for limited in [False,True]:
        code=f"""#eval do
  for m in [:16] do
    IO.println (packedPair 2 {str(limited).lower()} {str(joint).lower()} m)
"""
        checkpairs(list(map(literal_eval,execute(where,code))),menus,limited)


def run(where,build=False):
    rows=list(map(literal_eval,execute(where,"""#eval packedPair 2 false false 0
#eval packedPair 2 false true 1
#eval packedPair 2 true true 12""")))
    assert rows==[[],[0,1,2,3],[2,3]]
    print("Empty and nonempty permission thresholds")
