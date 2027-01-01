"""Inspect bounded schedules over every parent position among three ports."""
from ast import literal_eval
from itertools import combinations, product
from forklimited_controls import execute


def layouts():
    for i,h,k in product(range(4),range(1,5),range(2,6)):
        yield [a for a in range(4) if a!=i],i,h,k


def plan(ids,i,h,k):
    out=[]
    for a,b in combinations(ids,2):
        if h==1 or k==2 or (h==2 and max(a,b)<i):
            out.append([a,b])
        else:
            out.extend([[a]+[b]*(k-1),[b]+[a]*(k-1)])
    return out


def run(where,build=False):
    src="#eval do\n"
    for ids,i,h,k in layouts():
        src+=f"  IO.println (schedule {ids} {i} {h} {k})\n"
    out=execute(where,src)
    values=set()
    for case,line in zip(layouts(),out,strict=True):
        expected=plan(*case)
        assert sorted(literal_eval(line))==sorted(expected)
        values.add(len(expected))
    assert values=={3,5,6}
    print(len(out),"panel checks, counts",sorted(values))
