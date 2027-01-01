"""All loop-free directed graphs on two visible and two hidden vertices."""
from itertools import product, permutations
from range_order_control import answer
from forkcap_controls import execute


def graphs():
    possible=list(permutations(range(4),2))
    for mask in product([0,1],repeat=len(possible)):
        yield [e for b,e in zip(mask,possible) if b]


def length(g,ids,i):
    x,y=ids
    return next((k for k in range(2,6) if any(answer(g,[x]*a+[y]*(k-a))!=(k,i)
                for a in range(1,k))),None)


def run(where,build=False):
    for ids,i,cap in [([1,2],0,4),([0,1],2,3)]:
        records=[(length(g,ids,i),g) for g in graphs()]
        assert max(k or 0 for k,g in records)==cap
        cases=[(k,next(g for j,g in records if j==k)) for k in [None,*range(2,cap+1)]]
        src="#eval do\n"+"".join(f"  IO.println ((first {ids} {g} 4 {i}).getD 0)\n" for _,g in cases)
        assert execute(where,src)==[str(k or 0) for k,g in cases]
        print(ids,i,len(records),"graphs, cap",cap,"representatives",cases)
