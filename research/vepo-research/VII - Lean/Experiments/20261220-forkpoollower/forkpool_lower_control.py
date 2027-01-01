"""Try to defeat both private modifications with one fresh question."""
from itertools import product
from collections import Counter
from range_order_control import answer
from forkpool_controls import execute
from forkpool_fan_control import parse


def subsets(ids):
    for mask in product([False,True],repeat=len(ids)):
        yield [x for x,on in zip(ids,mask) if on]


def run(where,build=False):
    ids=[2,3,4]
    model=[(x,1) for x in ids]
    gs=[model,model[1:],model+[(3,0),(4,0)]]
    src="""#eval do
  let ids := [2,3,4]
  let a := graph ids 5 1
  let b := dropEdge ids 1 2
  let c := addEdges ids 5 1 2 0
  IO.println [a,b,c]
  for g in [a,b,c] do
    IO.println (pairBits ids g 5 1 3)
"""
    lines=execute(where,src)
    print(lines)
    assert parse(lines[0])==gs
    assert list(map(parse,lines[1:]))==[(True,True),(False,True),(True,False)]
    counts=Counter()
    words=[w for n in range(2,5) for w in product(ids+[5,6],repeat=n)]
    for a in subsets(ids):
        for b in subsets(ids+[5]):
            ext=[(5,i) for i in a]+[(6,j) for j in b]
            for w in words:
                m,x,y=[answer(g+ext,w) for g in gs]
                counts[m==x,m==y]+=1
    print(sum(counts.values()),counts)
    assert set(counts)=={(True,False),(False,True),(True,True)}
