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
        from choose import Choices,cheapest
        from math import comb
        def shape(p):return [(len(g[0]),) if len(g)==1 else (g[0],len(g[1]),len(g[2])) for g in p]
        def check(key,p,q,n,lo,hi):
            w=stats[key]
            circuit=Choices()
            root=circuit.weight(range(n),lo,hi)
            costs={i:sum(len(g[2])-len(g[1]) for g in p if len(g)==3 and g[0]==i) for i in range(n)}
            probes=cheapest(shape(p),shape(q),circuit,root,costs,work=w)
            assert w['cells']<15000000
            first=None
            for cost,s in probes:
                x,y=_emit(p,s),_emit(q,s)
                w.update(calls=1,inspected=len(x)+len(y))
                if x!=y:
                    first=(cost,sum(1<<i for i in s))
                    break
            if n<=12:
                def candidates():
                    for k in range(lo,hi+1):
                        for s in combinations(range(n),k):
                            if _emit(p,s)!=_emit(q,s):yield sum(costs[i] for i in s),sum(1<<i for i in s)
                assert min(candidates(),default=None)==first
                w['direct']+=1
            else:
                basis=cheapest(shape(p),shape(q),circuit,root,costs,exact_support=False)
                assert next(((c,sum(1<<i for i in s)) for c,s in basis if _emit(p,s)!=_emit(q,s)),None)==first
                if key==1:assert first is None
            possible=[]
            for ix,g in enumerate(q):
                if len(g)!=3:continue
                i=g[0]
                for bit,word in enumerate(g[1:]):
                    if not word or not 0<=lo-bit<=n-1:continue
                    order=sorted((j for j in range(n) if j!=i),key=lambda j:(costs[j],j))
                    enabled=order[:lo-bit]+([i] if bit else [])
                    possible.append((sum(costs[j] for j in enabled),sum(1<<j for j in enabled),ix,bit))
            if possible:
                price,mask,ix,bit=max(possible)
                t=list(q)
                gate=list(t[ix])
                gate[bit+1]=(b'\0',)+gate[bit+1][1:]
                t[ix]=tuple(gate)
                for ordinal,(cost,s) in enumerate(probes,1):
                    if _emit(p,s)!=_emit(t,s):
                        assert (cost,sum(1<<i for i in s))==(price,mask)
                        w.update(late=1,final=ordinal==len(probes),latecalls=ordinal)
                        break
                else:raise AssertionError()
            w.update(cases=1,found=first is not None,probes=len(probes),possible=sum(comb(n,j) for j in range(lo,hi+1)))
        n=len(names)
        check(1,p,split(p),n,n//2,n//2)
print(C,stats[1])
