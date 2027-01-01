from random import Random
from collections import Counter
from quotient import Chains
rng=Random(277)
for _ in range(1216):rng.randrange(1<<31)
def reverse(rows):
    # Low 16 bits label required predecessors, high 4 bits coverage obligations.
    chain=[1<<(16+j) for j in range(4)]
    pred=[0]*16
    succ=[0]*16
    at={}
    def key(x):
        u,v=x.split('.')
        return 4*int(u)+int(v)
    for p,e in rows:
        if e is None:at[sum(p)]=p
        else:
            x,y=map(key,e)
            pred[y]|=1<<x;succ[x]|=1<<y
    source=((4,4,4,4),(0,)*6+(sum(chain),))
    layers=[{source:1}]
    edges=[]
    work=0
    for t in reversed(range(16)):
        dp=Counter()
        links=[]
        for state,r in layers[-1].items():
            p,due=state
            free=sum(((1<<k)-1)<<(4*i) for i,k in enumerate(p))
            for i,k in enumerate(p):
                if not k:continue
                assert work<200000
                work+=1
                j=4*i+k-1
                if free&succ[j]:continue
                q=p[:i]+(k-1,)+p[i+1:]
                if t in at and q!=at[t]:continue
                remove=(1<<j)|chain[i]
                if due[0]&~remove:continue
                # Every pending request needs one of the remaining labels of
                # its indicated chain if that request will mature before t.
                added=pred[j]|chain[i]
                shift=tuple(v&~remove for v in due[1:])+(added,)
                if any(q[u]==0 and chain[u]&v for v in shift[:t] for u in range(4)):continue
                nxt=q,shift
                links.append((state,nxt))
                dp[nxt]+=r
        assert dp
        layers.append(dp)
        edges.append(links)
    ways=dict.fromkeys(layers[-1],1)
    supported=Counter()
    for ix in reversed(range(16)):
        temp=Counter()
        for state,nxt in edges[ix]:
            if nxt in ways:
                temp[state]+=ways[nxt]
                if ix:supported[state[0]]+=layers[ix][state]*ways[nxt]
        ways=temp
    return ways[source],supported,work
def cases():
    chains=tuple(tuple(f'{i}.{j}' for j in range(4)) for i in range(4))
    model=Chains(chains,7)
    for j in range(12):
        z=sum((rng.sample(range(4),4) for _ in range(4)),[])
        seq=[iter(c) for c in chains]
        word=tuple(next(seq[i]) for i in z)
        first=model.sample(12,rng.randrange(1<<31))
        def explain(p):
            chosen={x for c,n in zip(chains,p) for x in c[:n]}
            return next(((x,y) for d in range(7,0,-1) for x,y in zip(word,word[d:])
                         if x not in chosen and y in chosen),None)
        yield model,tuple((p,explain(p)) for p in first)
used=0
checked=0
for i,(model,rows) in enumerate(cases()):
    number,support,work=reverse(rows)
    result=model.analyze(rows)
    assert result.words==number and result.support==support
    print(i,work,number,len(support),result.transitions,flush=True)
    used+=work;checked+=result.transitions
print('totals',used,checked)
