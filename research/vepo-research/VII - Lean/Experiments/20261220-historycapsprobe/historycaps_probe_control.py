"""Read parents directly from the Lean probes and score them by BFS."""
from ast import literal_eval
from historycaps_controls import execute
from walk_local_control import distances
from range_order_control import answer


pre="""def emitQuery (B k : Nat) (w ds : Word) : IO Unit := do
  let x := w.headD 0
  let mono := w.all (· == x)
  let I := fun z => z<B
  let e := if mono then probe I B k x else rails I B k x (fun y => ds[y]?.getD 0)
  let v := if mono then test B k w.tail else w.map (tip B k)
  let size := if mono then k+2+B else 2*k+1+B
  IO.println v
  IO.println ((List.range size).map fun j => (B+j,e.parents (B+j)))
"""


def emit(where,cases):
    src=pre+"#eval do\n"
    for B,k,w,ds in cases:
        src+=f"  emitQuery {B} {k} {w} {ds}\n"
    lines=iter(map(literal_eval,execute(where,src)))
    for B,k,w,ds in cases:
        v,rows=next(lines),next(lines)
        assert len(v)==len(w) and len(set(v))==max(2,len(set(w)))
        ext=[(x,y) for x,ps in rows for y in ps]
        assert all(x>y for x,y in ext)
        fresh=[set(distances(ext,x))-{*range(B)} for x in v]
        assert set.intersection(*fresh)=={B}
        expected=k if len(set(w))==1 else sum(min(k,ds[i]) for i in w)
        assert answer(ext,v)==(len(w)+expected,B) or len(set(w))==1
        assert sum(distances(ext,x)[B] for x in v)==expected+len(w)
        yield ext,v
    assert not list(lines)


def run(where,build=False):
    base=[(1,0),(2,0)]
    other=[(1,0),(2,3),(3,0)]
    cases=[(4,4,[1,2,1,2],[0,1,1,0]),(4,0,[1,1,1],[0]*4)]
    (ext,v),(mono,u)=emit(where,cases)
    assert answer(base+ext,v)==(8,0)
    assert answer(other+ext,v)==(8,4)
    assert answer(base+mono,u)==(3,1)
    # Move the second tip to the first chain at depth one.
    shared=[(x, y if x!=v[1] or y<4 else 5) for x,y in ext]
    assert answer(base+shared,v)==answer(other+shared,v)==(4,5)
    assert answer(base+mono,[u[0]]*3)==(0,u[0])
    print("two branches separate, merging them or reusing the single child masks a score")
