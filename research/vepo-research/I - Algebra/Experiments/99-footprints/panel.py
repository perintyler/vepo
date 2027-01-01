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
            from surgery import compile_index
            from orbit import alignments
            from itertools import chain
            z=compile_index(shape(p),shape(q),circuit,root,costs,work=w)
            raw=list(chain.from_iterable(v for g in p+q for v in (g if len(g)==1 else g[1:])))
            assert len(raw)==z.slots
            _,tests=alignments(shape(p),shape(q),[s for _,s in z.probes])
            edges=[[(i+k,j+k) for i,j,d in tests[s] for k in range(d)] for _,s in z.probes]
            from footprints import Footprints
            from game import Audit
            w.update(candidates_files=1)
            if len(z.edges)>9:return
            ranks=[r for i,j,r in z.edges]
            touched=[set() for _ in raw]
            for j,(a,b,r) in enumerate(z.edges):
                touched[a].add(j)
                touched[b].add(j)
            audit=Footprints(ranks,touched,2)
            baseline=Audit(ranks,2,2)
            def test(i):
                a,b,r=z.edges[i]
                return raw[a]==raw[b]
            def truth():
                return next((r for i,r in enumerate(ranks) if not test(i)),None)
            f=set()
            u=set(range(len(ranks)))
            def settle(update,initial):
                nonlocal f,u
                f-=update;u|=update
                req=audit.repair(f,u)
                assert initial or len(req)<=2
                w['setup' if initial else 'repair']+=len(req)
                for i in req:
                    u.remove(i)
                    if not test(i):f.add(i)
                assert audit.viable(f,u)
                ans=min((ranks[i] for i in f),default=None)
                b=baseline.repair(test) if initial else baseline.step(update,test)
                assert ans==b==truth()
            settle(set(),True)
            for i,t in enumerate(touched):
                orig=raw[i]
                for value in (b'\0',orig):
                    raw[i]=value
                    settle(t,False)
                    w['updates']+=1
            w.update(files=1,uniform=baseline.work['queries'],states=audit.work['states'])
        n=len(names)
        check(1,p,split(p),n,n//2,n//2)
        check(3,p,p[::-1],n,n//2,n//2)
print(C)
for i in (1,3):print(i,stats[i])
