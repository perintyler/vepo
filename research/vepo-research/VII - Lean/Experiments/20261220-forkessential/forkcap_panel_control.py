"""Check fixed-panel lower-bound inputs by exhausting every admissible word."""
from ast import literal_eval
from itertools import product, combinations, permutations
from forkcap_controls import execute
from forkcap_dag_control import acyclic
from range_order_control import answer


def run(where,build=False):
    ids=[0,2,4]
    i=1
    src="#eval do\n"
    for k in range(2,7):
        src+=f"  IO.println (panel {k} {ids})\n"
        for x,y in permutations(ids,2):
            src+=f"  IO.println (exampleGraph {ids} {x} {y} 1 5 (privateDepth 1 {y} {k}) false)\n"
    out=iter(map(literal_eval,execute(where,src)))
    count=0
    for k in range(2,7):
        panel=next(out)
        assert len(panel)==(3 if k==2 else 6)
        assert len({tuple(sorted(w)) for w in panel})==len(panel)
        for x,y in permutations(ids,2):
            g=next(out)
            assert acyclic(g)
            want=sorted([x]+[y]*(k-1))
            assert sum(sorted(w)==want for w in panel)==1
            for j in range(2,k+1):
                for w in product(ids,repeat=j):
                    correct=(0,w[0]) if len(set(w))==1 else (j,i)
                    assert (answer(g,w)!=correct)==(sorted(w)==want)
                    count+=1
    assert next(out,None) is None
    for x,y in combinations(ids,2):
        for k in range(2,7):
            for w in product(ids,repeat=k):
                if len(set(w))>=2:
                    assert (answer([(x,y)],w) is not None)==(set(w)=={x,y})
                    count+=1
    print(count,"word checks, 30 separating DAGs and three isolated edge controls")
