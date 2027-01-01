from opt import *
from anchors import gaps,decode
from itertools import combinations,product,count
from math import prod
C=Counter()
def tally(a,b,chain,literal=False):
    dp=Counter({0:1})
    rows=list(gaps(a,b,chain))
    for (x,y),marker in rows:
        if x!=y:
            shift=len(y)-len(x)
            dp.update({k+shift:v for k,v in dp.items()})
    assert dp[0]==dp[len(b)-len(a)]
    if literal:
        result=set()
        for seq in product(*(dict.fromkeys(pair) for pair,_ in rows)):
            text=sum((x+z for x,(_,z) in zip(seq,rows)),())
            assert decode(a,b,chain,text)==tuple(pair.index(x) for x,(pair,z) in zip(seq,rows) if pair[0]!=pair[1])
            if len(text)==len(a):
                result.add(text)
            C['vector']+=1
        assert len(result)==dp[0]
    return dp[0]

def gadget(n,edges):
    m=len(edges)
    T=12*m+12
    values=[[[],[]] for i in range(n)]
    for e,(u,v) in enumerate(edges):
        for b in range(2):
            s=T//3+1+2*e+b
            assert T//3<s<T//2
            values[u][b].append(s)
            values[v][1-b].append(T-s)
    ids=count(2)
    a=[next(ids)]
    b=a[:]
    blocks=[]
    for table in values:
        f=[0]*(T+len(table[0])+2)
        b.extend(f)
        pair=[]
        for row in table:
            parts=[next(ids) for _ in range(len(row)+1)]
            pair.append(parts)
            a.extend(parts)
        blocks.append(pair)
        for j in [1,0]:
            b.append(pair[j][0])
            for x,w in zip(pair[j][1:],table[j]):
                b.extend([0]*w)
                b.append(x)
            b.extend(f)
        a.append(next(ids))
        b.append(a[-1])
    a.extend([1]*T)
    a.append(next(ids))
    b.append(a[-1])
    return tuple(a),tuple(b),blocks

def check(n,E):
    a,b,blocks=gadget(n,E)
    C['tokens']+=len(a)+len(b)
    assert C['tokens']<=2000000
    value,chain=optimize(a,b,C)
    gold=0
    bpos={t:j for j,t in enumerate(b) if t>=2}
    for bits in product(range(2),repeat=n):
        skip={t for r,p in zip(blocks,bits) for t in r[1-p]}
        chosen=[(i,bpos[t]) for i,t in enumerate(a) if t>=2 and t not in skip]
        assert len(chosen)==len(chain)
        choices=sum(x!=y for (x,y),z in gaps(a,b,chosen))
        assert choices==2*len(E)+2*n+1
        c=tally(a,b,chosen,n<=2)
        assert c==1+sum(bits[u]!=bits[v] for u,v in E)
        gold=max(gold,c)
        C['assignment']+=1
    assert gold==value==tally(a,b,chain)
    C['graphs']+=1

def all_words(x):
    seen={}
    for k in range(len(x)+1):
        for i in combinations(range(len(x)),k):
            seen.setdefault(tuple(x[u] for u in i),i)
    return seen
samples=[x for k in range(5) for x in product([1,2],repeat=k)]
for a,b in product(samples,repeat=2):
    lhs,rhs=all_words(a),all_words(b)
    common=lhs.keys()&rhs.keys()
    length=max(map(len,common))
    value,chain=optimize(a,b,C)
    scores=[tally(a,b,list(zip(lhs[w],rhs[w])),True) for w in common if len(w)==length]
    assert len(chain)==length and value==max(scores)==tally(a,b,chain)
    C['distinct']+=min(scores)!=max(scores)
    C['small']+=1
print('small',C,flush=True)
for n in range(1,5):
    E=list(combinations(range(n),2))
    for x in range(1<<len(E)):
        check(n,[edge for i,edge in enumerate(E) if x>>i&1])
print('graph',C,flush=True)
assert C['vector']<=300000 and C['cells']+C['assignment']<=500000
