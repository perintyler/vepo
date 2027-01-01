"""Compare sparse probes with exhaustive words up to the given length."""
from itertools import product, permutations
from forkclass_controls import execute
from range_order_control import answer


def variants():
    extra=[(0,1),(2,1),(4,1),(1,2),(3,4),(0,4),(4,4),(4,3)]
    for bits in product([0,1],repeat=len(extra)):
        yield [(0,3),(2,3)]+[p for p,b in zip(extra,bits) if b]


def run(where,build=False):
    ids=[0,2,4]
    count=ok=flips=words=0
    for g in variants():
        agreed=True
        for k in range(2,6):
            for w in product(ids,repeat=k):
                want=(0,w[0]) if len(set(w))==1 else (k,3)
                words+=1
                if answer(g,w)!=want:
                    agreed=False
            sparse=all(answer(g,[x]+[y]*(k-1))==(k,3) for x,y in permutations(ids,2))
            assert agreed==sparse
            if k==2:
                pairs=sparse
            flips+=pairs and not agreed
            count+=1
            ok+=agreed
    assert flips and ok
    src="""#eval do
  IO.println (suite [0,2,4] 4)
  IO.println (first [0,2,4] [(0,3),(2,3),(4,3),(3,4)] 5 3)
"""
    result=execute(where,src)
    assert result==[str([[x]+[y]*3 for x,y in permutations(ids,2)]),"(some 3)"],result
    print(words,"words,",count,"checks,",ok,"matching models,",flips,"pair-only false positives")
    print(result)
