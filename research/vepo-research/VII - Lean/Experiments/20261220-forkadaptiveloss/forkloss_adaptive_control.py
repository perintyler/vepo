"""Enumerate all bounded marked erasures in a small adaptive example."""
from itertools import product
from forkloss_controls import execute
from forkloss_early_control import pre, call, check


def run(where,build=False):
    g=[(1,0),(2,0)]
    cases=[([1,2],3,0,2,2,es,list(mask))
           for es in [g,[],g+[(1,3),(3,2)],g+[(2,3),(3,1)]]
           for mask in product([True,False],repeat=4) if sum(mask)<=2]
    src=pre+"#eval do\n"+"".join(call(*c) for c in cases)
    src+="""
  IO.println (play (ForkLoss.read [1,2] [(1,0),(2,0)]) (adaptive [1,2] 3 0 2 2) [true,true,true]).1
  IO.println (play (fun _ => none) (adaptive [1,2] 3 0 2 2) []).1
"""
    out=execute(where,src)
    lengths=[check(x,y,*c) for x,y,c in zip(out[:-2:2],out[1:-2:2],cases,strict=True)]
    assert out[-2:]==["false","false"] and max(lengths)==4
    print(len(lengths),"adaptive traces,",sum(lengths),"attempts, excessive losses and false absence rejected")
