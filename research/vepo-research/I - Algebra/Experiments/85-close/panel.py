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
        def check(key,p,q):
            names=sorted({g[0] for g in p+q if len(g)==3})
            h=support_bound(p,q)
            k=len(names)
            w=linked_difference(p,q)
            candidates=sum(comb(k,i) for i in range(h+1))
            ctr=stats[key]
            ctr.update(cases=1,k=k,h=h,equal=w is None,volume=2**k,basis=candidates)
            if candidates<=10000:
                test=0
                found=False
                for j in range(h+1):
                    for bits in combinations(names,j):
                        test+=1
                        if _emit(p,bits)!=_emit(q,bits):
                            found=True
                            break
                    if found:break
                assert found==(w is not None)
                ctr.update(tests=test,verified=1)
            if k<=3:
                changed=sum(_emit(p,s)!=_emit(q,s) for j in range(k+1) for s in combinations(names,j))
                assert not changed or changed>=2**(k-h)
                ctr['direct']+=1
        cyclic=rename(p,3)
        check(1,cyclic,split(cyclic))
        check(3,cyclic,rename(p,1))
        check(999,p,p[::-1])
        stats.setdefault(0,Counter())
        check(0,p,[(a,)])
print(C)
for i,v in stats.items():print(i,v)
