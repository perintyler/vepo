"""Execute the graph and printed probe together, checking the actual exposed interface."""
from ast import literal_eval
from graphlib import TopologicalSorter
from historycertificate_controls import execute
from historyprobe_input_control import edges,view


def replay(where,cases,bulk=None):
    src="""def out (k m n : Nat) (t s : List Word) : IO Unit := do
  match atCap k m n t s with
  | none => IO.println "[]"
  | some (p,r) =>
    IO.println [p.ids.length,p.bound,p.source,p.dest]
    IO.println p.ids
    IO.println p.high
    IO.println p.low
    IO.println r.pattern
    IO.println r.schedule
    IO.println r.query
#eval do
"""
    calls=bulk or "".join(f"  out {k} {m} {n} {t} {s}\n" for k,m,n,t,s in cases)
    data=iter(map(literal_eval,execute(where,src+calls)))
    for k,m,n,t,s in cases:
        info=next(data)
        if not info:
            yield None
            continue
        size,b,x,y=info
        ids,h,g,w,rows,q=(next(data) for _ in range(6))
        assert size==len(set(ids))==len(ids) and 2<=size<=k
        assert set(g)<set(h) and set(h)-set(g)=={(x,y)} and not {x,y}&set(ids)
        assert max(ids)<b and all(max(e)<b for e in h)
        sorter=TopologicalSorter()
        for i,j in h:
            sorter.add(i,j)
        list(sorter.static_order())
        assert w in s and len(w)==len(q) and len(rows)<=7+len(set(w))
        f=dict(zip(w,q))
        assert [f[i] for i in w]==q and len(set(w))==len(set(q))
        extra=edges(ids,h,rows,q,n)
        a,b=view(h+extra,q),view(g+extra,q)
        assert a!=b
        yield size,w,rows,q,a,b
    assert not list(data)


def run(where,build=False):
    cases=[(2,0,1,[[0,0,1]],[[7,3,1]]),(2,1,1,[[0,1]],[[7,3,1]])]
    for i,res in enumerate(replay(where,cases)):
        size,w,rows,q,a,b=res
        assert size==2 and len(rows)==len(set(w))==3
        assert all(len(ps)==1 for _,ps in rows)
        if i==0:
            assert a[1]==b[1] and a[2]!=b[2] and len(a[0])==2
        else:
            assert a[1]!=b[1]
        print("projected replay",w,q,a,b)
