"""Minimize depth via nontrivial two-way partitions of the candidate set."""
from ast import literal_eval
from functools import cache
from ranked_controls import execute
from ranked_fixed_control import layouts
from ranked_shape_control import cols


def minimum(ids,xs):
    @cache
    def depth(ys):
        if len(ys)<=1:
            return 0
        choices=[]
        for sig in cols(ids,ys):
            a=tuple(y for y,b in zip(ys,sig) if b)
            b=tuple(y for y,b in zip(ys,sig) if not b)
            if a and b:
                choices.append(1+max(depth(a),depth(b)))
        return min(choices)
    return depth(tuple(xs))


def run(where,build=False):
    cases=list(layouts())+[([0,1],[2,3,4,5]),([1,3,5],[6,2,4,0]),([0,1],[]),([0,1],[4])]
    src="""def printAnswers (ids xs : Word) : IO Unit :=
  IO.println ((List.range 5).map fun k => (can ids k xs).toNat)
#eval do
"""
    src+="".join(f"  printAnswers {ids} {xs}\n" for ids,xs in cases)
    out=execute(where,src)
    budgets=0
    for (ids,xs),line in zip(cases,out,strict=True):
        need=minimum(ids,xs)
        results=literal_eval(line)
        assert results==[int(k>=need) for k in range(5)]
        for e in range(3):
            for k in range(5):
                budgets+=1
                assert results[max(0,k-e)]==int(not need or k>=need+e)
    assert minimum(*cases[-4])==3 and minimum(*cases[-3])==2
    print(len(cases),"layouts,",budgets,"budget checks, four worlds cost three or two")
