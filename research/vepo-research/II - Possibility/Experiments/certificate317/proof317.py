"""Independent checks on a trusted mixed-CNF instance. No planner imports."""
from collections import defaultdict,Counter
from functools import cache
from itertools import permutations
from pathlib import Path
import json,sys
class Cost(Counter):
    def add(self,k,n,limit=40_000_000):
        self[k]+=n
        if self[k]>limit:raise OverflowError(k)
def scc(G,w):
    w.add('graph',len(G)+sum(map(len,G.values())))
    R={v:[]for v in G}
    for i,row in G.items():
        for j in row:R[j].append(i)
    def dfs(H,order):
        seen=set()
        for i in order:
            if i in seen:continue
            stack=[(i,False)]
            result=[]
            while stack:
                v,end=stack.pop()
                if end:result.append(v)
                elif v not in seen:
                    seen.add(v)
                    stack.append((v,True))
                    stack.extend((j,False)for j in H[v])
            yield result
    return list(dfs(R,reversed([v for row in dfs(G,G)for v in row])))
def horn(V,C,w):
    edges={i:set()for i in V}
    for sign in [1,-1]:
        active={i:1<<i for i in V}
        rules=[]
        for c in C:
            out=[v*sign for v in c if v*sign>0]
            if len(out)==1:rules.append((out[0],[-v*sign for v in c if v*sign<0]))
        changed=True
        while changed:
            changed=False
            w.add('rules',len(rules))
            for i,L in rules:
                bits=-1
                for j in L:bits&=active[j]
                if bits&~active[i]:
                    active[i]|=bits;changed=True
        for i,bits in active.items():
            while bits:
                j=(bits&-bits).bit_length()-1;bits&=bits-1
                a,b=(j,i)if sign>0 else(i,j)
                edges[a].add(b)
    assert sum(map(len,edges.values()))<=200000
    return edges
def simplify(P,C,tied,w,extra=None):
    single={}
    rep={i:single.setdefault(p,i)if p in tied else i for i,p in P.items()}
    V={i:P[i]for i in set(rep.values())}
    R=set()
    for c in C:
        z={rep[v]if v>0 else -rep[-v]for v in c}
        if not any(-x in z for x in z):R.add(tuple(sorted(z)))
    w.add('mapping',len(P)+len(C))
    G={i:set()for i in V}
    for c in R:
        if len(c)==2:G[-c[0]].add(c[1])
    if extra:
        for i,adj in extra.items():G[rep[i]].update(rep[v]for v in adj)
    return V,R,G
def peak(P,G,w):
    return max(len({P[i]for i in row})for row in scc(G,w))
def minimum(cores,w):
    @cache
    def go(todo):
        w.add('memo',1,50000)
        if not todo:return {frozenset()}
        uncovered=min(todo,key=lambda r:(len(r),tuple(sorted(r))))
        ans=set()
        for p in sorted(uncovered):
            branch=go(tuple(r for r in todo if p not in r))
            ans.update(a|{p}for a in branch)
            w.add("options",len(branch),200000)
        k=min(map(len,ans))
        return {x for x in ans if len(x)==k}
    return sorted(go(tuple(frozenset(c)for c in cores)),key=lambda q:sorted(q))
def candidates(P,C,cores,w,strong):
    H=horn(P,C,w)if strong else None
    k=peak(P,H or simplify(P,C,set(),w)[2],w)
    print("base",strong,k,flush=True)
    def load(T):
        V,R,G=simplify(P,C,T,w,H)
        return peak(V,G,w)
    bad=[i for i,c in enumerate(cores)if load(set(c))<=8]
    print("unsupported",bad,w,flush=True)
    if k!=8 or bad:return []
    solutions=minimum(cores,w)
    assert len(solutions)<=5000
    print("minimum",len(solutions[0]),len(solutions))
    live=[u for u in solutions if load(set(P.values())-u)<=8]
    print("live",len(live),[sorted(s)for s in live[:3]],w)
    return live
if __name__=='__main__':
    d=json.loads(Path(sys.argv[1]).read_bytes())
    for strong in [False,True]:
        candidates(dict(enumerate(d['p'],1)),d['c'],d['o'],Cost(),strong)
