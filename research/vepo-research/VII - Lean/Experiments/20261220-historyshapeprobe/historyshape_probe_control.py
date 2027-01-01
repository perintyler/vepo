"""Realize an arbitrary mixed survivor subset. Check order and scores separately."""
from itertools import combinations
from ast import literal_eval
from historyshape_controls import execute
from forkexit_family_control import observe
from range_order_control import answer


def faces(w):
    ids=list(dict.fromkeys(w))
    return [w]+[list(v) for k in range(2,len(ids)+1) for v in combinations(ids,k)]


pre="""def query (w v fs ds : Word) (B k : Nat) : IO Unit := do
  let f := fun i => fs[i]?.getD 0
  let d := fun i => ds[i]?.getD 0
  let e := wire w v B k (v.headD 0) f d
  let nodes := List.range' B (2*k+1) ++ w.eraseDups.map (tip B k)
  IO.println (w.map (tip B k))
  IO.println (nodes.map fun z => (z,e.parents z))
"""


def emit(where,cases):
    src=pre+"#eval do\n"
    for w,v,f,d,B,k in cases:
        assert B>sum(w) and v in faces(w)
        src+=f"  query {w} {v} {f} {d} {B} {k}\n"
    lines=iter(map(literal_eval,execute(where,src)))
    for w,v,f,d,B,k in cases:
        raw,rows=next(lines),next(lines)
        tags={x:B+2*k+1+x for x in w}
        assert raw==[tags[x] for x in w] and len(dict(rows))==len(rows)
        ext=[(x,y) for x,ps in rows for y in ps]
        chosen=[tags[x] for x in v]
        mx=observe(ext,raw)[0]
        assert mx==list(dict.fromkeys(chosen))
        assert all(dict(rows)[tags[x]]==[] for x in set(w)-set(v))
        yield ext,raw,chosen
    assert not list(lines)


def run(where,build=False):
    w=[2,0,2,1,3,1,3]
    f=[4,5,4,6]
    g=[(4,0),(5,1),(1,0),(6,0)]
    d=[1,2,1,1]
    trials=[]
    for v in faces(w):
        for k in range(3):
            trials.append((w,v,f,d,15,k))
    for (_,v,_,_,B,k),(ext,raw,chosen) in zip(trials,emit(where,trials),strict=True):
        old=answer(g,[f[x] for x in v])
        root=sum(min(d[x],k) for x in v)
        t,c=min((root,B),old)
        assert answer(g+ext,chosen)==(t+len(v),c)
        if set(w)!=set(v):
            assert answer(g+ext,raw) is None
    print(len(trials),"queries with mixed survivors, including collapsed old labels")
