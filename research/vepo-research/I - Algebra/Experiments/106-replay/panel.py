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
totals={(k,s,b):Counter() for k in (1,3) for s in (False,True) for b in (False,True)}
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
            from replay import Replay,farthest
            from directed import Directed
            touched=[set() for _ in raw]
            for j,(a,b,r) in enumerate(z.edges):
                touched[a].add(j)
                touched[b].add(j)
            def test(i):
                a,b,r=z.edges[i]
                return raw[a]==raw[b]
            status=[test(i) for i in range(len(z.edges))]
            for ranked in (False,True):
                ranks=[r if ranked else 0 for a,b,r in z.edges]
                for reverse in (False,True):
                    order=list(range(len(raw)))[::(-1 if reverse else 1)]
                    ids=[i for i in order for _ in range(2)]
                    trace=[touched[i] for i in ids]
                    g=Replay(ranks,touched,status)
                    first=g.start()
                    online=[first]+[g.step(e) for e in trace]
                    greedy=farthest(ranks,touched,status,trace)
                    direct=Directed(ranks,touched,status)
                    for e in trace:direct.step(e,lambda i: True)
                    assert g.work['groups']<=min(sum(map(len,greedy)),direct.work['queries'])
                    if not ranked:assert sum(map(len,greedy))<=min(sum(map(len,online)),direct.work['queries'])
                    for plan in (online,greedy):
                        failed={i for i,v in enumerate(status) if not v}
                        for j,(i,e,q) in enumerate(zip(ids,trace,plan[1:])):
                            assert len(q)<=2
                            if j%2==0:old=raw[i]; raw[i]=b'\0'
                            else:raw[i]=old
                            failed.difference_update(e)
                            failed.update(x for x in q if not test(x))
                            assert min((ranks[v] for v in failed),default=None)==min((v for x,v in enumerate(ranks) if not test(x)),default=None)
                    totals[key,ranked,reverse].update(files=1,steps=len(trace),eager=sum(map(len,trace)),online=sum(map(len,online)),farthest=sum(map(len,greedy)),direct=direct.work['queries'],certificates=g.work['groups'])
        n=len(names)
        check(1,p,split(p),n,n//2,n//2)
        check(3,p,p[::-1],n,n//2,n//2)
print(C)
for i in sorted(totals):print(i,totals[i])
