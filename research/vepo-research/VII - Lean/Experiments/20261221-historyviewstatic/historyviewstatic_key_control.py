"""Check equality of pinned keys directly on the finite cube."""
from historyviewfocus_narrow_control import collapse,ranks,queries,product,literal_eval
from historyviewstatic_controls import execute


def run(where,build=False):
    for e in [True,False]:
        code=f"""attribute [local instance] HistoryMenuCatalog.bitDec
#eval do
  for ws in [[],[[2,5]],[[3,5]],[[]],[[2,5],[3,5]]] do
    for s in cube 2 do
      let k := pinKey (extra {str(e).lower()}) s ws
      for x in cube 2 do
        IO.println ((cube 2).map fun y => (decide (k x=k y)).toNat)
"""
        actual=list(map(literal_eval,execute(where,code)))
        a,b,c=queries(e)
        expected=[]
        for row in [(0,)*4,a,b,c,tuple(zip(a,b))]:
            for s in range(4):
                p=collapse(row,s)
                expected.extend([int(u==v) for v in p] for u in p)
        assert actual==expected
    print("640 static key equality checks")
