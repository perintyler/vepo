"""Check first disagreement by exhaustive search and by a path family."""
from ast import literal_eval
from itertools import product
from forkclass_controls import execute
from range_order_control import answer
from forkclass_sparse_control import variants


def run(where,build=False):
    cases=[]
    for g in variants():
        ids=[0,2,4]
        shortest=next((k for k in range(2,6)
                       if any(answer(g,w)!=(k,3) for w in product(ids,repeat=k) if len(set(w))>1)),None)
        cases.append((ids,g,5,3,shortest))
    for d in range(2,21):
        for y,i in [(1,2),(2,1)]:
            path=[0]+list(range(3,d+2))+[y]
            g=[(0,i),(y,i)]+list(zip(path,path[1:]))
            cases.append(([0,y],g,3,i,d+int(y>i)))
    # Identical winner ID at different scores.
    cases.append(([1,3],[(1,0),(3,2),(2,0)],4,0,2))
    src="""def shortestCheck (ids : Word) (es : Edges) (b i : Nat) : IO Unit := do
  IO.println ((first ids es b i).getD 0)
  IO.println ((distinguish ids es b i).getD [])
#eval do
"""
    for ids,g,b,i,k in cases:
        src+=f"  shortestCheck {ids} {g} {b} {i}\n"
    out=execute(where,src)
    n=0
    for (ids,g,b,i,k),value,data in zip(cases,out[::2],out[1::2],strict=True):
        w=literal_eval(data)
        assert int(value)==len(w)==(k or 0),(ids,g,k,value,data)
        if w:
            assert set(w)<=set(ids) and len(set(w))==2 and answer(g,w)!=(k,i)
            n+=1
    print(len(cases),"graphs,",n,"shortest witnesses, path lengths 2..20 in both tie orders")
    print("cost-only example",cases[-1],out[-2:])
