"""Rank-sensitive effects of a binary winner query on fork histories."""
from itertools import product
from forkbit_controls import execute
from range_order_control import answer


def bridge(t):
    return [(t,0),(t+1,1),(t+2,0),(t+3,t+2),(t+4,t+3),(t+5,t+4),
            (t+6,t+1),(t+6,t+5)]


def family(n):
    return [[]]+[[(0,i),(1,i)] for i in range(2,n+2)]


def run(where,build=False):
    t=7
    pop=family(5)
    g=bridge(t)
    assert [answer(w+g,[t,t+6]) for w in pop]==[(6,0)]+[(5,i) for i in range(2,t)]
    src=""
    for i,w in zip([0]+list(range(2,t)),pop,strict=True):
        src+=f"example : choose (book {w+g} [{t},{t+6}]) [{t},{t+6}] = some ({i},{6 if i==0 else 5}) := by decide +kernel\n"
    assert execute(where,src)==[]
    count=0
    for ext in [g,g[:-1],[(t,0),(t,1),(t+1,t)]]:
        for length in [2,3]:
            for word in product([0,1,t,t+1,t+6],repeat=length):
                row=[answer(w+ext,word) for w in pop]
                for target in range(t):
                    bits=[bool(r and r[1]==target) for r in row]
                    assert min(sum(bits),len(bits)-sum(bits))<=1
                    count+=1
    # A tied score against a middle-ranked visible ID splits four worlds evenly.
    near=[(7,3),(8,4),(9,3),(10,9),(11,10),(12,8),(12,11)]
    results=[answer(near+[(3,i),(4,i)],[7,12]) for i in [1,2,5,6]]
    assert results==[(5,1),(5,2),(5,3),(5,3)]
    print(count,"binary observations, six kernel winners, changed-order tie",results)
