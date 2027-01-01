"""Exhaust four-rank DAGs and compare calculated prices and Boolean decisions."""
from itertools import permutations
from forkone_controls import execute
from forkpool_lower_control import subsets
from forkpool_count_control import dag
from forkpool_pair_control import member
from forkpool_fan_control import parse


def run(where,build=False):
    graphs=[g for g in subsets(list(permutations(range(4),2))) if dag(g)]
    assert len(graphs)==543
    for ids,i,h in [([1,2,3],0,1),([2,3],1,2)]:
        expected=[member(ids,g,i) for g in graphs]
        for j in range(0,len(graphs),140):
            src=f"""#eval do
  for g in ({graphs[j:j+140]} : List Edges) do
    IO.println (ForkOne.play {ids} g {i} {h} 4 false)
"""
            assert list(map(parse,execute(where,src)))==expected[j:j+140]
        print(len(graphs),ids,i,h,sum(expected))
    cases=[(v,i,h) for v in subsets(list(range(5))) if len(v)>=2
           for i in range(5) if i not in v for h in range(1,4)]
    src="#eval do\n"+"".join(f"  IO.println (ForkOne.price {v} {i} {h})\n" for v,i,h in cases)
    out=list(map(int,execute(where,src)))
    assert out==[1+int(len(v)>=3 and h>=2 and any(j not in v for j in range(i))) for v,i,h in cases]
    print(len(out),"price checks",out.count(2),"two")
