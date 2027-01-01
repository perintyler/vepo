"""Construct private paths and compare exact support and multiplicity thresholds."""
from itertools import combinations_with_replacement, permutations
from forkcap_dag_control import acyclic
from forklimited_plan_control import layouts
from forklimited_controls import execute
from forklimited_upper_control import agrees


def witnesses(ids,i,h,k):
    for x,y in permutations(ids,2):
        n=0 if h==1 or k==2 else 1 if h==2 or i<=y else 2
        path=[x]+list(range(4,4+n))+[y]
        es=[(a,i) for a in ids]+list(zip(path,path[1:]))
        assert acyclic(es) and n+1<=h
        yield x,y,n,es


def candidates(ids,k):
    return [w for j in range(2,k+1) for w in combinations_with_replacement(ids,j)
            if len(set(w))>=2]


def run(where,build=False):
    src="#eval do\n"
    results=[]
    count=0
    for ids,i,h,k in layouts():
        for x,y,n,g in witnesses(ids,i,h,k):
            src+=f"  IO.println (Envelope.ForkLimited.depth {i} {h} {k} {y})\n"
            results.append(str(n))
            seen=False
            for w in candidates(ids,k):
                v=w.count(x)*(n+1)
                bad=set(w)=={x,y} and (v<len(w) or v==len(w) and y<i)
                assert bad==(not agrees(g,w,i))
                count+=1
                seen|=bad
            assert seen
    assert execute(where,src)==results
    print(len(results),"calibrated paths,",count,"support and multiplicity checks")
