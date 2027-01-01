"""Evaluate Lean's plan against ID observations on actual extension edges."""
from ast import literal_eval
from itertools import product,combinations
from historyfrontier_controls import execute
from historyterminal_bit_control import subsets
from range_order_control import answer


def plan(where,values):
    src="""def enc (a : Action) : List Nat :=
  match a with
  | .absent => []
  | .yes s c => [s,c,1]
  | .no s c => [s,c,0]
def trial (opt : Option (Nat × Nat)) : IO Unit := IO.println ((steps opt).map enc)
#eval do
"""
    for v in values:
        src+="  trial "+("none" if v is None else f"(some ({v[1]},{v[0]}))")+"\n"
    rows=dict(zip(values,map(literal_eval,execute(where,src)),strict=True))
    for v,row in rows.items():
        assert row==([[]] if v is None else [[v[0],v[1],1]]+
                     ([[v[0]-1,v[1],0]] if v[0]>0 else []))
    return rows


def raw(g,w,step):
    if not step:
        return answer(g,w) is None
    s,c,positive=step
    b=100
    a,*rest=w
    first=b+s+1
    sites=[first]+[b+s+2+x for x in rest]
    chain=[(j,j-1) for j in range(b+1,first)]
    extra=[(first,a),(first,b+s)]+[(b+s+2+x,y) for x in set(rest) for y in [x,b]]
    return (answer(g+chain+extra,sites)[1]==c)==bool(positive)


def compare(where,graphs,words):
    refs={answer(g,w) for g,w in product(graphs,words)}
    steps=plan(where,sorted(refs,key=lambda r:r or (-1,-1)))
    count=0
    for g,w in product(graphs,words):
        target=answer(g,w)
        for v,qs in steps.items():
            assert all(raw(g,w,q) for q in qs)==(v==target)
            count+=1
    return count


def run(where,build=False):
    graphs=list(subsets(list(combinations([2,0,1],2))))
    words=[w for n in range(2,5) for w in product(range(3),repeat=n)]
    print(compare(where,graphs,words),"checks including absence, zero and positive costs")
