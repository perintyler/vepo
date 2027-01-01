"""A preview may reveal the next required key through the error payload."""
from historyobligationcompile_graph_control import display,preamble,execute,literal_eval,product
from historypreview_compare_control import game


def evaluate(where,cases):
    script=preamble+"""def forecasts (raw : List (List Item)) (d : Nat) : IO Unit := do
  let ts := pack raw
  let dst : Cap Nat := ⟨1,2,fun k => k+1⟩
  IO.println (preview ts aliasKey d dst).toNat
#eval do
"""
    for ts,d in cases:
        script+=f"  forecasts {display(ts)} {d}\n"
    return [bool(literal_eval(s)) for s in execute(where,script)]


def run(where,build=False):
    a=((2,0),(1,0),(10,0),(0,1))
    b=((0,0),(1,0),(11,0),(1,1))
    c=((0,0),(1,0),(10,0),(1,1))
    assert evaluate(where,[([a,b],1),([a,c],1),([a,c],2)])==[True,False,True]
    groups=[[],[()],[( (10,1), )],[((1,1),)],[a,c],[c,a,a],[a],[c],
            [a[:2]+a[3:],c[:2]+c[3:]]]
    cases=list(product(groups,range(6)))
    out=evaluate(where,cases)
    for (ts,d),bit in zip(cases,out,strict=True):
        mapped={tuple((k%2 if k<10 else None,bool(h)) for k,h in t) for t in ts}
        assert bit==game(mapped,d,(1,2,(1,2)))
    print(len(out),"games plus three payload contrasts")
