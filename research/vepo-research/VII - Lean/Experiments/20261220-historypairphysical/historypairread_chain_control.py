"""Feed the decision tree observed IDs from separately constructed extensions."""
from ast import literal_eval
from historypairread_controls import execute
from historypairexact_chain_control import emit
from itertools import permutations
from walk_local_control import distances
from range_order_control import answer


def recover(where,graphs):
    cases=[]
    skipped=0
    for g,ids in graphs:
        k=max(n for x in ids for n in distances(g,x).values())
        for x,y in permutations(ids,2):
            old=answer(g,[x,y])
            if old is None:
                skipped+=1
                continue
            n,z=old
            if z==x:
                x,y=y,x
            cases.append((g,x,y,z,k,n))
    unique=sorted({(x,y,l) for g,x,y,z,k,n in cases for l in range(1,2*k+2)})
    chains=dict(zip(unique,emit(where,unique),strict=True))
    src="""def evaluate (x y z k : Nat) (bits : List Nat) : IO Unit := do
  let q := fun l => (bits[l]?.getD 0)==1
  let t := strategy k x y z
  IO.println (readout q t,trace q t)
#eval do
"""
    for g,x,y,z,k,n in cases:
        bits=[0]+[int(answer(g+chains[x,y,l],[x,100])[1]==z) for l in range(1,2*k+2)]
        src+=f"  evaluate {x} {y} {z} {k} {bits}\n"
    for line,(_,x,y,z,k,n) in zip(execute(where,src),cases,strict=True):
        a,qs=literal_eval(line)
        assert a==n and len(qs)<=(2*k-2).bit_length()
        assert all(1<=l<=2*k+1 for l in qs)
    return len(cases),skipped


def run(where,build=False):
    from historypaircost_joint_control import roots
    graphs=[(g,[0,1]) for k in range(2,12) for g in roots(k)]
    assert recover(where,graphs)==(40,0)
    print("40 prices recovered from chain response tables")
