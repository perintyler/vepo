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
from game import Audit
class Deferred:
    def __init__(self,index,data,budget,work):
        self.index=index
        self.work=work
        self.tied,b=budget
        self.data=list(data)
        self.edges=index.edges
        self.touch=[[] for _ in self.data]
        for k,(i,j,r) in enumerate(self.edges):
            self.touch[i].append(k)
            self.touch[j].append(k)
        self.a=Audit([e[2] for e in self.edges] if self.tied else range(len(self.edges)),2,b)
        self.rank=self.a.repair(self.test)
        self.pending=len(self.edges)-self.a.work['queries']
    def test(self,k):
        self.work['comparisons']+=1
        x,y,_=self.edges[k]
        return self.data[x]==self.data[y]
    def earliest(self):
        if self.rank is None:return None
        return self.index.probes[self.rank if self.tied else self.edges[self.rank][2]]
    def replace(self,i,value):
        self.data[i]=value
        old=self.work['comparisons']
        self.rank=self.a.step(self.touch[i],self.test)
        self.work['peak']=max(self.work['peak'],self.work['comparisons']-old)
        return self.earliest()
B=[(t,b) for t in (True,False) for b in (2,3,8)]
D={(key,b):Counter() for key in (1,3) for b in B}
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
            degree=Counter()
            forest=Counter()
            labels=list(range(z.slots))
            def rep(i):
                while labels[i]!=i:i=labels[i]
                return i
            for test in edges:
                for i,j in test:
                    degree.update((i,j))
                    if rep(i)!=rep(j):
                        forest.update((i,j))
                        labels[rep(i)]=rep(j)
            assert sum(forest.values())==2*len(z.edges)
            def scan():
                for e,probe in zip(edges,z.probes):
                    for i,j in e:
                        w['scan']+=1
                        if raw[i]!=raw[j]:return probe
                return None
            watch=z.monitor(raw,work=w)
            w.update(init=len(z.edges),cases=1,stored=z.slots)
            variants={b:Deferred(z,raw,budget=b,work=D[key,b]) for b in B}
            original=watch.earliest()
            for b,v in variants.items():
                assert v.earliest()==original
                D[key,b]['init']+=len(z.edges)-v.pending
            assert (original is None)==(key==1)
            for i in range(len(raw)):
                was=raw[i]
                for value in (b'\0',was):
                    raw[i]=value
                    prev=w['comparisons']
                    now=watch.replace(i,value)
                    assert now==scan()
                    for b,v in variants.items():
                        before=D[key,b]['comparisons']
                        assert v.replace(i,value)==now
                        D[key,b]['zero']+=before==D[key,b]['comparisons']
                    delta=w['comparisons']-prev
                    assert delta<=2
                    w['peak']=max(w['peak'],delta)
                    w['raw_peak']=max(w['raw_peak'],degree[i])
                    w['forest_peak']=max(w['forest_peak'],forest[i])
                    w.update(edits=1,raw=degree[i],mst=forest[i],touches=delta,
                             changed=now!=original)
        n=len(names)
        check(1,p,split(p),n,n//2,n//2)
        check(3,p,p[::-1],n,n//2,n//2)
print(C)
for i in (1,3):print(i,stats[i])

for x,w in D.items():print(x,w,w["comparisons"]-w["init"])
