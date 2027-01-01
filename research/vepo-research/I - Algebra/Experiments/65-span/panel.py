from trace_verify import index_paths
from collections import Counter
from large import graph,profile

def analyze(groups,work):
    graph_in=graph(groups)
    current=Counter()
    plan=index_paths(*graph_in,work=current)
    old=plan.mass
    work['paths']+=old
    work['graphs']+=1
    remaining=list(groups)
    branches=0
    for i in reversed(range(len(groups))):
        opts=remaining.pop()
        if len(opts)==2:
            branches+=1
            x,y=sorted(opts,key=len)
            mode='optional' if y[len(y)-len(x):]==x else 'isolated'
            work[mode]+=1
            if branches>1:
                # Control rebuilding the same graph index at each branching stage.
                scratch=Counter()
                again=index_paths(*graph_in,work=scratch)
                assert again.mass==old
                work['rebuild_steps']+=scratch['steps']
                work['rebuild_pairs']+=scratch['pairs']
        else:
            mode='constant'
        verdict,part=plan.divide(opts)
        if verdict=='unknown':
            assert mode=='optional'
            work['abstain']+=1
            # Reseed only from independently known true input for remaining stages.
            plan=index_paths(*graph(remaining),work=current) if remaining else None
            graph_in=graph(remaining) if remaining else None
            branches=0
            old=plan.mass if plan else 1
            if remaining:
                work['reseeds']+=1
            continue
        assert verdict=='yes'
        assert part.mass*len(opts)==plan.mass
        for b in (0,-1):
            w=sum((g[b] for g in remaining),())
            assert part.count(w)==1
            work['point_checks']+=1
        work['cert_'+mode]+=1
        plan=part
    if plan:
        assert plan.mass==1 and plan.count(())==1
    work.update(current)
    assert work['steps']+work['rebuild_steps']<=3000000
    assert sum(work[k] for k in ('pull_edges','pull_rows','repeat_edges','row_labels','products'))<=6000000
from git_line_order import lines,matches,load
from anchors import optimum,gaps,decode
from collections import Counter
from itertools import islice

def earliest(a,b):
    # independent table for maximum length and lex-first anchor word.
    row=[()]*(len(b)+1)
    for x in reversed(a):
        new=[()]*(len(b)+1)
        for j in reversed(range(len(b))):
            new[j]=(x,)+row[j+1] if x==b[j] else min([new[j+1],row[j]],key=lambda w:(-len(w),w))
        row=new
    i=j=0
    chain=[]
    for token in row[0]:
        i=a.index(token,i)
        j=b.index(token,j)
        chain.append((i,j))
        i+=1
        j+=1
    return chain

from large import trial
ids,_,regular,_,source=load()
print(ids[-1],source)
C=Counter()
for path,versions in sorted(regular.items()):
    for (_,s),(_,t) in zip(versions,versions[1:]):
        if not s or not t or s==t or max(len(s),len(t))>10000:
            continue
        if C['cases']>=100 or C['bytes']+len(s)+len(t)>2000000:
            continue
        C['bytes']+=len(s)+len(t)
        a,b=tuple(lines(s)),tuple(lines(t))
        if max(len(a),len(b))>160 or C['cells']+len(a)*len(b)>400000:
            continue
        C['cells']+=len(a)*len(b)
        groups=[tuple(dict.fromkeys(w+marker for w in pair)) for pair,marker in gaps(a,b,earliest(a,b))]
        analyze(groups,C)
print(C)
