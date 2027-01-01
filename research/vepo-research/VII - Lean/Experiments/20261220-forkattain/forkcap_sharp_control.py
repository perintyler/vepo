"""Check realized graph edges, hidden support, acyclicity and shortest lengths."""
from ast import literal_eval
from itertools import product
from forkcap_dag_control import acyclic
from forkcap_controls import execute
from range_order_control import answer


def path(ids,i,n,loop):
    x,y=ids
    nodes=[i if loop else x]+list(range(3,3+n))+[y]
    return [(a,i) for a in ids]+list(zip(nodes,nodes[1:]))


def run(where,build=False):
    src="""def inspectChain (ids : Word) (y i n : Nat) (b : Bool) : IO Unit := do
  let g := exampleGraph ids 1 y i 3 n b
  IO.println g
  IO.println ((first ids g 3 i).getD 0)
  IO.println ((distinguish ids g 3 i).getD [])
#eval do
"""
    cases=list(product([(0,2),(2,0)],range(15),[False,True]))
    for (y,i),n,b in cases:
        src+=f"  inspectChain [1,{y}] {y} {i} {n} {str(b).lower()}\n"
    out=execute(where,src)
    for ((y,i),n,b),row,limit,w in zip(cases,out[::3],out[1::3],out[2::3],strict=True):
        g,word=literal_eval(row),literal_eval(w)
        assert g==path([1,y],i,n,b) and acyclic(g)!=b
        assert len({a for e in g for a in e}-{1,y})==n+1
        k=max(2,n+1+int(b)+int(i<y))
        assert len(word)==int(limit)==k and answer(g,word)!=(k,i)
        assert all(answer(g,[1]*a+[y]*(j-a))==(j,i) for j in range(2,k) for a in range(1,j))
    print(len(cases),"sharp examples with 1..15 hidden IDs, both tie orders, cycles and DAGs")
