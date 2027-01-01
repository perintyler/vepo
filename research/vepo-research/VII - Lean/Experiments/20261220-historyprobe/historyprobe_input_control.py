"""Read the Lean schedule as printed, preserving row order and symbol repetitions."""
from ast import literal_eval
from historyprobe_controls import execute
from historyartifact_mark_control import packets
from historyboth_entry_control import view


def programs(where,kind,words):
    src=f"""def out (w : Word) : IO Unit := do
  let p := {kind} w
  IO.println p.pattern
  IO.println p.schedule
  IO.println p.query
#eval do
"""
    it=iter(map(literal_eval,execute(where,src+"".join(f"  out {v}\n" for v in words))))
    for w in words:
        pattern,rows,query=next(it),next(it),next(it)
        assert pattern==w and len(w)==len(query)
        names=dict(zip(w,query))
        assert [names[x] for x in w]==query and len(set(query))==len(names)
        yield rows,query
    assert not list(it)


def edges(ids,h,rows,query,n):
    known=set(ids)
    old=known|{i for e in h for i in e}
    extra=[]
    for i,ps in rows:
        assert i not in old|known and set(ps)<=known and len(ps)<=n
        known.add(i)
        extra.extend((i,j) for j in ps)
    assert set(query)<=known
    return extra


def run(where,build=False):
    words=[[7,4],[7,4,7]]
    cases=[(0,0,[words[1]],[words[0]]),(1,0,[words[0]],[words[1]])]
    for (ids,h,g),(rows,q) in zip(packets(where,cases),programs(where,"original",words),strict=True):
        assert not rows and not edges(ids,h,rows,q,0) and view(h,q)!=view(g,q)
    print("two original words, zero fresh rows, direct and ordinary switches")
