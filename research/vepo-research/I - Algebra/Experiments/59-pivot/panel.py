from collections import Counter
from git_line_order import lines,load
from compare import verify
from trace_cuts import compile_sparse
from trace_plan import compile_traces
from trace_triple import compile_triple

def counts(words):
    a,b,c=map(Counter,words)
    common=a.keys()&b.keys()&c.keys()
    return (sum(a[x]*b[x]*c[x] for x in common),
            4*sum(a[x]*b[x]+a[x]*c[x]+b[x]*c[x] for x in common))

def trial(words,c,sparse=True):
    plan=compile_triple(*words,work=c)
    baseline=compile_traces(words,work=c,max_edges=500000-c['raw_edges'])
    assert plan.stages==baseline.stages
    if sparse:
        assert compile_sparse(words,work=c)==baseline
    verify(words,plan.stages,c)
    c.update(cases=1,events=sum(map(len,words)),stages=len(plan.stages),
             kept=sum(len(w) for g in plan.stages for w in g),
             branch=sum(len(g)>1 for g in plan.stages),
             deterministic=all(len(g)==1 for g in plan.stages))
ids,_,regular,_,source=load()
print(ids[-1],source,flush=True)
c=Counter()
for path,versions in sorted(regular.items()):
    for triple in zip(versions,versions[1:],versions[2:]):
        inputs=[s for _,s in triple]
        if not all(inputs) or max(map(len,inputs))>10000 or any(s==t for s,t in zip(inputs,inputs[1:])):
            continue
        n=sum(map(len,inputs))
        if c['cases']>=100 or c['bytes']+n>2000000:
            continue
        c['bytes']+=n
        words=tuple(tuple(lines(s)) for s in inputs)
        if max(map(len,words))>160:
            continue
        m,p=counts(words)
        if c['triple']+m>200000 or c['cells']+p>1000000:
            c['skipped']+=1
            continue
        c['triple']+=m
        old=c['cells']
        trial(words,c)
        assert c['cells']==old+p
print('git',c,flush=True)
for n in (24,96):
    for mode,words in [('distinct',tuple(tuple(range(n-i)) for i in range(3))),
                       ('unary',tuple('a'*(n-i) for i in range(3))),
                       ('alternate',tuple(('abc'[j:]+'abc'[:j])*(n//3) for j in range(3)))]:
        c=Counter()
        m,p=counts(words)
        trial(words,c,m<=30000)
        print(n,mode,m,c)
