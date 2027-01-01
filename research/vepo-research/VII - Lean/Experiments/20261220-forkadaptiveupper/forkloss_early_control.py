"""Independently rescore the exact words on a successful or short-circuit branch."""
from ast import literal_eval
from itertools import permutations
from range_order_control import answer
from forkloss_controls import execute


pre="""def inspectTrials (ids : Word) (b i h e : Nat) (es : Edges) (mask : List Bool) : IO Unit := do
  let (r,log) := play (ForkLoss.read ids es) (adaptive ids b i h e) mask
  IO.println r
  IO.println (log.map fun (w,v) => (w,match v with
    | none => (0,0,0)
    | some none => (1,0,0)
    | some (some (a,c)) => (2,a,c)))
"""


def call(ids,b,i,h,e,es,mask):
    return f"  inspectTrials {ids} {b} {i} {h} {e} {es} {str(mask).lower()}\n"


def expected(ids,i,h):
    limited=[x for x in ids if h==1 or h==2 and x<i]
    tests=[]
    for ports,longer in [(limited,False),(ids,True)]:
        for j,x in enumerate(ports):
            for back in range(1+int(longer)):
                for y in ports[j+1:]:
                    if longer and x in limited and y in limited:
                        continue
                    a,b=(y,x) if back else (x,y)
                    tests.append([a]+[b]*(h if longer else 1))
    return tests


def check(value,log,ids,b,i,h,e,es,mask):
    assert sum(mask)<=e
    tests=expected(ids,i,h)
    ok=True
    seen=[]
    for w in tests:
        while len(seen)<len(mask) and mask[len(seen)]:
            seen.append((w,(0,(0,0))))
        ans=answer(es,w)
        seen.append((w,(1,(0,0)) if ans is None else (2,(ans[1],ans[0]))))
        if ans!=(len(w),i):
            ok=False
            break
    assert seen==literal_eval(log) and value==str(ok).lower()
    assert len(seen)<=len(tests)+e
    return len(seen)


def run(where,build=False):
    ids=[1,2,3]
    g=[(x,0) for x in ids]
    cases=[(ids,4,0,3,0,es,[]) for es in [g,[]]+[g+[(x,4),(4,y)] for x,y in permutations(ids,2)]]
    src=pre+"#eval do\n"+"".join(call(*c) for c in cases)
    out=execute(where,src)
    lengths=[check(x,y,*c) for x,y,c in zip(out[::2],out[1::2],cases,strict=True)]
    assert lengths[:2]==[6,1] and sorted(lengths[2:])==list(range(1,7))
    print("model, empty, and six isolated directional failures",lengths)
