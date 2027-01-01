"""Check exact layers against simple paths through three vertices."""
from ast import literal_eval
from itertools import product
from layer_radius_control import simple, execute


def run(where,build=False):
    arcs=list(product(range(3),repeat=2))
    src=f"""def arcs : Edges := {arcs}
#eval do
  for i in List.range 512 do
    let es := (arcs.zipIdx.filter (fun p : (Nat × Nat) × Nat => Nat.testBit i p.2)).map Prod.fst
    for x in List.range 3 do
      IO.println (generate es x, (List.range 4).map (partialSheet es x))
"""
    out=execute(where,src)
    assert len(out)==1536
    for i,line in enumerate(out):
        es=[e for j,e in enumerate(arcs) if (i//3)>>j&1]
        x=i%3
        table,levels=literal_eval(line)
        expected=simple(es,x)
        assert dict(table)==expected and len(table)==len(expected)
        for n,ds in enumerate(levels):
            assert dict(ds)=={y:m for y,m in expected.items() if m<=n}
    es=[(0,0),(0,1),(0,2),(0,2),(2,3)]
    src=""
    for g in (es,es[::-1]):
        src+=f"""example : check {g} 0 (generate {g} 0) = true := by decide +kernel
example : check {g} 0 (partialSheet {g} 0 1) = false := by decide +kernel
#eval IO.println (generate {g} 0)
"""
    tables=list(map(literal_eval,execute(where,src)))
    assert len(tables)==2 and all(dict(t)==simple(es,0) for t in tables)
    print(len(out),"tables,",4*len(out),"partial layers, four kernel checks")
