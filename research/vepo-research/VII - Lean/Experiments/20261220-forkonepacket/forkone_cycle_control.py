"""Check the cyclic branch on all three-node graphs and test wrong promises."""
from itertools import product
from forkone_controls import execute
from forkone_rows_control import pre,call,check,parse,member
from forkpool_lower_control import subsets


def run(where,build=False):
    gs=list(subsets(list(product(range(3),repeat=2))))
    expected=[member([1,2],g,0) for g in gs]
    for j in range(0,len(gs),128):
        src=f"""#eval do
  for g in ({gs[j:j+128]} : List Edges) do
    IO.println (ForkOne.play [1,2] g 0 1 3 true)
"""
        assert list(map(parse,execute(where,src)))==expected[j:j+128]
    print(len(gs),"cyclic-allowed inputs,",sum(expected),"matches")
    g=[(2,0),(3,0),(0,1),(1,3)]
    p=[(2,1),(3,1),(4,1),(2,0),(3,0)]
    cases=[([2,3],g,4,0,2,c) for c in (False,True)]
    cases.extend(([2,3,4],p,5,1,h,c) for h in (1,2) for c in (False,True))
    lines=iter(execute(where,pre+"#eval do\n"+"".join(call(*x) for x in cases)))
    assert [check(lines,*x) for x in cases]==[True,False,True,True,False,False]
    assert not list(lines)
    print("wrong DAG and hidden promises admit false positives")
