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

def advance(w,d,i,c,label):
    for x in w:
        if i==len(d):
            break
        c[label]+=1
        if x==d[i]:
            i+=1
    return i

def benchmark(words,plan,c,rng):
    demands=[(),*words]
    for base in words:
        for _ in range(12):
            n=rng.randrange(1,len(base)+1)
            demands.append(tuple(base[i] for i in sorted(rng.sample(range(len(base)),n))))
    for d in demands:
        ok=all(advance(w,d,0,c,'original')==len(d) for w in words)
        i=0
        for group in plan.stages:
            if i==len(d):
                break
            c['dispatches']+=1
            i=min(advance(w,d,i,c,'compiled') for w in group)
        assert ok==(i==len(d))==(plan.avoids(d) is None)
        c['positive']+=ok
        c['demands']+=1

ids,_,regular,_,source=load()
print(ids[-1],source)
c=Counter()
rng=Random(551)
for path,versions in sorted(regular.items()):
    for (_,s),(_,t) in zip(versions,versions[1:]):
        if not s or not t or s==t or max(len(s),len(t))>10000:
            continue
        if c['cases']>=100 or c['bytes']+len(s)+len(t)>2000000:
            continue
        c['bytes']+=len(s)+len(t)
        a,b=tuple(lines(s)),tuple(lines(t))
        if max(len(a),len(b))>160 or c['cells']+len(a)*len(b)>400000:
            continue
        c['cells']+=len(a)*len(b)
        plan=compile_traces((a,b),work=c)
        verify((a,b),plan.stages,c)
        benchmark((a,b),plan,c,rng)
        c.update(cases=1,initial=len(a)+len(b),stages=len(plan.stages),
                 kept=sum(len(x) for group in plan.stages for x in group),
                 choice=sum(len(g)>1 for g in plan.stages))
print(c)
