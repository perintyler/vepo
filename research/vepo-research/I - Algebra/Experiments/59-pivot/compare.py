from collections import Counter
from random import Random
from git_line_order import lines,load
from trace_plan import compile_traces
from bisect import bisect_left

def postings(word):
    d={}
    for j,v in enumerate(word):
        d.setdefault(v,[]).append(j)
    return d

def step(rows,state,x):
    cursors=[]
    for row,i in zip(rows,state):
        hits=row.get(x,())
        j=bisect_left(hits,i)
        if j==len(hits):
            return None
        cursors.append(hits[j]+1)
    return tuple(cursors)

def verify(words,stages,c):
    original=list(map(postings,words))
    compiled=[list(map(postings,g)) for g in stages]
    letters=set().union(*original)
    jumps={}
    for j,g in enumerate(compiled):
        for x in set.intersection(*(set(d) for d in g)):
            jumps.setdefault(x,[]).append(j)
    root=((0,)*len(words),(-1,()))
    queue=[root]
    seen={root}
    for raw,(j,pos) in queue:
        c['v_states']+=1
        for x in letters:
            c['v_tests']+=1
            assert c['v_tests']<=3000000 and c['v_states']<=1000000
            r=step(original,raw,x)
            s=step(compiled[j],pos,x) if j>=0 else None
            k=j
            if s is None:
                hits=jumps.get(x,())
                i=bisect_left(hits,j+1)
                if i<len(hits):
                    k=hits[i]
                    s=step(compiled[k],(0,)*len(compiled[k]),x)
                    assert s is not None
            assert (r is None)==(s is None)
            if r is not None:
                target=r,(k,s)
                if target not in seen:
                    seen.add(target)
                    queue.append(target)
    # Every other token rejects both because all stage tokens came from inputs.

