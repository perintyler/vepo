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

from frame import frame_binary
from branch_map import branch_map
from itertools import product
def spell(plan,bits):
    it=iter(bits)
    return sum((g[next(it)] if len(g)>1 else g[0] for g in plan),())
ids,_,regular,_,source=load()
print(ids[-1],source)
C=Counter()
stats={i:Counter() for i in (1,3,999)}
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
        from basis import learn_once
        from once import _emit
        from linked import linked_difference
        from itertools import combinations
        from random import Random
        p=[]
        names=[]
        for g in groups:
            if len(g)==1:p.append(g)
            else:
                p.append((len(names),*g))
                names.append(len(names))
        from support import support_bound
        from math import comb
        from linked import linked_difference
        from itertools import combinations
        C['cases']+=1
        def rename(p,m):return [(g[0]%m,*g[1:]) if len(g)==3 else g for g in p]
        def split(p):
            return [f for g in p for f in ([g] if len(g)==1 else [(g[0],g[1],()),(g[0],(),g[2])])]
        from target import compile_target
        def emit(p,enabled):return sum((g[0] if len(g)==1 else g[1+int(g[0] in enabled)] for g in p),())
        for k,plan in [(1,split(p)),(3,rename(split(p),4))]:
            w=stats[k]
            costs={i:1 for i,_,_ in (g for g in plan if len(g)==3)}
            enabled=set(costs) if k==1 else {i for i in costs if i%2==0}
            target=emit(plan,enabled)
            if k==1:assert target==b
            res=compile_target(plan,target,costs,work=w)
            assert res is not None and emit(plan,res.enabled)==target
            w.update(cases=1,choices=len(costs),masks=1<<len(costs),ways=res.count,
                     saved=len(enabled)-res.price,ambiguity=res.count>1)
            w['peak']=max(w['peak'],res.width)
            if len(costs)<=10:
                all_masks=[{i for i in costs if j>>i&1} for j in range(1<<len(costs))]
                good=[e for e in all_masks if emit(plan,e)==target]
                assert res.count==len(good) and res.price==min(map(len,good))
                w.update(expanded=len(all_masks))
            assert compile_target(plan,(None,)+target[1:],costs) is None
            w.update(negative=1)
print(C)
for i in (1,3):print(i,stats[i])
