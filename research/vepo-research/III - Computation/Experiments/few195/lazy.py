from collections import Counter
from functools import cache
from itertools import product,combinations
cost=Counter()
def tick(k):
    assert cost['ops']<4000000
    cost['ops']+=1;cost[k]+=1
def witness(nodes,root,known):
    # Nodes >1, false 0 and true 1. SAT by backwards marking on a read-once diagram.
    choice={}
    @cache
    def possible(k):
        tick('sat')
        if k<2:return k==1
        b,kids=nodes[k]
        for j in ((known[b],) if b in known else range(len(kids))):
            tick('arc')
            if possible(kids[j]):
                choice[k]=j
                return True
        return False
    ok=possible(root)
    possible.cache_clear()
    if not ok:return None
    word={}
    k=root
    while k>1:
        tick('path')
        b,kids=nodes[k]
        if b not in known:word[b]=choice[k]
        k=kids[choice[k]]
    return word
def dispatch(forest,w,read=None):
    if read is None:read={}
    unfinished=set(range(len(forest)))
    matches=[]
    history=[]
    while unfinished:
        trial=dict(read)
        chosen=[]
        plan={}
        for i in sorted(unfinished):
            word=witness(*forest[i],trial)
            if word is None:continue
            chosen.append(i)
            trial.update(word)
            plan.update(word)
        if not chosen:break
        history.append((len(chosen),len(plan)))
        for b in plan:
            assert b not in read
            tick('read')
            read[b]=w[b]
        for i in chosen:
            nodes,k=forest[i]
            while k>1:
                tick('check')
                b,kids=nodes[k]
                if b not in read:break
                k=kids[read[b]]
            if k<2:
                unfinished.remove(i)
                if k:matches.append(i)
    return sorted(matches),len(read),history
def direct(forest,w):
    seen=set()
    result=[]
    for i,(nodes,k) in enumerate(forest):
        while k>1:
            tick('direct')
            b,children=nodes[k];seen.add(b)
            k=children[w[b]]
        if k:result.append(i)
    return result,len(seen)

from math import prod
from collections import defaultdict
from itertools import combinations_with_replacement
def height(W,s):return [max(0,w-i//s) for i,w in enumerate(W)]
def cap(W,s):
    return min((sum(max(0,w-t) for w in W)+s*t*(t+1)//2,t) for t in range(max(W)+1))
def make(W,s):
    heights=height(W,s)
    # Variable order is the reverse of allocation order of columns.
    n=sum(heights)
    cols=[];D=[0]*n
    F=[]
    for i,h in enumerate(heights):
        if not h:break
        col=list(range(n-h,n));n-=h
        prev=cols[i%s::s]
        rad=2+prod(map(len,prev))
        assert rad<4096
        for x in col:D[x]=rad
        cubes=[]
        for marker,target in enumerate(product(*prev),2):
            for y in col:
                tick('cube')
                cubes.append({x:int(x!=y) if x!=y else marker for x in col}|{x:0 for x in target})
        cols.append(col)
        G=[None,None]
        nodes={}
        def build(C):
            if not C:return 0
            if not C[0]:
                assert len(C)==1
                return 1
            b=min(C[0])
            H=[[] for _ in range(D[b])]
            for c in C:
                tick('trie')
                assert min(c)==b
                v=c.pop(b)
                H[v].append(c)
            children=tuple(build(U) for U in H)
            assert len(set(children))>1
            key=b,children
            if key not in nodes:nodes[key]=len(G);G.append(key)
            return nodes[key]
        k=build(cubes)
        depth=[-10**6,0]
        for b,t in G[2:]:
            assert all(u<2 or G[u][0]>b for u in t)
            depth.append(1+max(depth[u] for u in t))
        assert depth[k]==W[i]
        F.append((G,k))
    assert n==0
    return cols,D,F
def hybrid(W,s,F,x):
    target,t=cap(W,s)
    read={}
    B=[]
    for w,(G,k) in zip(W,F):
        for _ in range(max(w-t,0)):
            if k<2:break
            b,child=G[k]
            tick('prefix')
            if b not in read:read[b]=x[b]
            k=child[read[b]]
        B.append((G,k))
    a,d,H=dispatch(B,x,read)
    assert d<=target
    return a,d,t,H
def minimax(F,D):
    ans={}
    for v in product(*(range(x) for x in D)):
        ok,d=direct(F,v)
        ans[v]=bool(ok)
    @cache
    def go(X):
        tick('game')
        if len({ans[v] for v in X})==1:return 0
        best=len(D)
        for i in range(len(D)):
            bags=defaultdict(list)
            for v in X:
                tick('choice')
                bags[v[i]].append(v)
            if len(bags)>1:best=min(best,1+max(go(tuple(B)) for B in bags.values()))
        return best
    return go(tuple(ans))


class Miss:
    def __init__(self,cols):
        self.unseen={x:len(c) for c in cols for x in c}
        self.cols={x:c for c in cols for x in c}
        self.read={}
    def __getitem__(self,b):
        if b not in self.read:
            self.read[b]=int(any(v!=b and v not in self.read for v in self.cols[b]))
        return self.read[b]

def onepass(F,x):
    read={}
    result=[]
    trace=[]
    for i,(nodes,k) in enumerate(F):
        # One postorder sweep under only facts from earlier diagrams.
        nxt=[None,True]
        for b,children in nodes[2:]:
            chosen=None
            for v in ((read[b],) if b in read else range(len(children))):
                tick('post')
                if nxt[children[v]] is not None:
                    chosen=v
                    break
            nxt.append(chosen)
        if nxt[k] is None:continue
        word={}
        new=set()
        live=True
        while k>1:
            tick('path')
            b,children=nodes[k]
            assert b not in word
            if b not in read:
                new.add(b)
                read[b]=x[b]
            if live and nxt[children[read[b]]] is None:
                live=False
            val=read[b] if live else nxt[k]
            word[b]=val
            k=children[val]
        assert k==1
        if live:result.append(i)
        trace.append((i,word,new))
    return result,len(read),trace
def audit(W,s,tr):
    colors=[]
    for p,(i,w,new) in enumerate(tr):
        assert len(w)<=W[i]
        forbidden=set()
        conflicts=0
        for q,(j,v,earlier) in enumerate(tr[:p]):
            tick('pair')
            diff=[k for k in w.keys()&v.keys() if v[k]!=w[k]]
            if diff:
                assert set(diff)<=earlier
                forbidden.add(colors[q])
                conflicts+=1
        assert conflicts<=W[i]-len(new)
        colors.append(next(k for k in range(p+1) if k not in forbidden))
    if colors:assert max(Counter(colors).values())<=s
def diagram(values):
    nodes=[None,None]
    def rec(b,bits):
        if len(set(bits))==1:return bits[0]
        h=len(bits)//2
        x,y=rec(b+1,bits[:h]),rec(b+1,bits[h:])
        if x==y:return x
        t=(b,(x,y))
        if t not in nodes:nodes.append(t)
        return nodes.index(t)
    root=rec(0,values)
    return nodes,root
def width(g):
    nodes,k=g
    def depth(v):
        if v<2:return 0 if v else -1000
        return 1+max(map(depth,nodes[v][1]))
    return max(0,depth(k))

def lazy(F,x):
    read={}
    result=[]
    trace=[]
    for i,(nodes,k) in enumerate(F):
        chosen={}
        def possible(p):
            if p<=1:return bool(p)
            if p in chosen:return chosen[p] is not None
            b,children=nodes[p]
            choice=None
            for v in ((read[b],) if b in read else range(len(children))):
                tick('lazy')
                if possible(children[v]):
                    choice=v
                    break
            chosen[p]=choice
            return choice is not None
        if not possible(k):continue
        word={}
        new=set()
        live=True
        while k>1:
            tick('path')
            b,children=nodes[k]
            assert b not in word
            if b not in read:
                new.add(b)
                read[b]=x[b]
            if live and not possible(children[read[b]]):
                live=False
            val=read[b] if live else chosen[k]
            word[b]=val
            k=children[val]
        assert k==1
        if live:result.append(i)
        trace.append((i,word,new))
    return result,len(read),trace
def cube(d):
    G=[None,None]
    k=1
    for b,v in sorted(d.items(),reverse=True):
        G.append((b,tuple(k if i==v else 0 for i in [0,1])))
        k=len(G)-1
    return G,k

for n in (8,64,256):
    l=(n-1).bit_length()
    F=[cube(dict([(i,1)]+[(n+j,int(bit)) for j,bit in enumerate(f'{i:0{l}b}')])) for i in range(n)]
    x=[1]*n+[1]*l
    before=cost.copy()
    a,d,H=dispatch(F,x)
    b,e=direct(F,x)
    c,f,T=onepass(F,x)
    g,h,U=lazy(F,x)
    assert a==b==c==g and T==U
    print(n,d,e,f,h,cost-before)
import random
rng=random.Random(195)
for p in range(500):
    W=sorted([rng.randrange(1,5) for i in range(rng.randrange(1,6))],reverse=True)
    s=rng.randint(1,len(W))
    cols,D,F=make(W,s)
    idx=rng.sample(range(len(F)),len(F))
    for q in range(4):
        x=[rng.randrange(a) for a in D]
        H=[F[i] for i in idx]
        a,d,T=onepass(H,x)
        b,e,U=lazy(H,x)
        audit([W[i] for i in idx],s,T)
        assert a==b==direct(H,x)[0] and T==U and d==e<=cap(W,s)[0]
print(cost)

