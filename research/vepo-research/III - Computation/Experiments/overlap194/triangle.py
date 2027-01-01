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
def dispatch(forest,w):
    read={}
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

class Miss:
    def __init__(self,cols):
        self.unseen={x:len(c) for c in cols for x in c}
        self.cols={x:c for c in cols for x in c}
        self.read={}
    def __getitem__(self,b):
        if b not in self.read:
            self.read[b]=int(any(v!=b and v not in self.read for v in self.cols[b]))
        return self.read[b]
def instance(w,s):
    cols=[]
    cells=0
    forest=[]
    terms=[]
    for _ in range(s):
        earlier=[]
        for h in reversed(range(1,w+1)):
            col=tuple(range(cells,cells+h))
            cols.append(col)
            cells+=h
            for j,targets in enumerate(product(*earlier),2):
                for pivot in col:
                    tick('construct')
                    req={x:0 for x in targets}|{x:(j if x==pivot else 1) for x in col}
                    assert len(req)==w
                    nodes=[None,None]
                    k=1
                    for x,v in sorted(req.items(),reverse=True):
                        count=2
                        for prev in cols[len(cols)-len(earlier)-1:-1]:
                            if x in prev:break
                            count=(count-2 if count>2 else 1)*len(prev)+2
                        assert count>v
                        vec=[0]*count
                        vec[v]=k
                        nodes.append((x,vec))
                        k=len(nodes)-1
                    forest.append((nodes,k))
                    terms.append(req)
            earlier.append(col)
    return cols,forest,terms,cells
def compatible(a,b):
    tick('compatible')
    return all(b.get(i,v)==v for i,v in a.items())
for w in range(1,6):
    for s in (1,2,3):
        cols,F,T,n=instance(w,s)
        m=Miss(cols)
        a,d,H=dispatch(F,m)
        assert not a and d==n==s*w*(w+1)//2 and len(m.read)==n
        assert all(t<=s for t,r in H)
        print('adversary',w,s,len(T),n,H,cost['ops'],flush=True)
        if s==1 and w<=4:
            for x,y in combinations(T,2):assert not compatible(x,y)
            count=0
            masks=[]
            for col in cols:
                options=[]
                for r in range(len(col)):
                    for a in combinations(col,r):options.append({v:1 for v in a})
                for b in col:options.append({v:int(v!=b) for v in col})
                masks.append(options)
            for seq in product(*masks):
                partial={x:v for m in seq for x,v in m.items()}
                assert any(compatible(a,partial) for a in T)==(len(partial)<n)
                count+=1
            print('verified transcripts',w,count)
print(cost)

