from itertools import combinations
from operator import or_,and_
from unions import complete,Recovery
from guards import Plan,Leaf,put,delete,Guard,compose,compile_edits

def parts(n,p=(),k=0):
    if len(p)==n:yield p
    else:
        for i in range(k+1):
            yield from parts(n,p+(i,),max(k,i+1))

N=P=T=0
for n in range(1,5):
    pairs=list(combinations(range(n),2))
    for mask in range(1<<len(pairs)):
        edges=[e for i,e in enumerate(pairs) if mask>>i&1]
        d=[1<<i for i in range(n)]
        for i,j in edges:d[j]|=d[i]
        X=[x for x in range(1<<n) if all(not x>>j&1 or x>>i&1 for i,j in edges)]
        if n==4 and len(X)>6:continue
        congr=[[],[]]
        ix={x:i for i,x in enumerate(X)}
        for f in parts(len(X)):
            P+=1
            assert P<=200000
            eq=[(x,y) for x,y in combinations(X,2) if f[ix[x]]==f[ix[y]]]
            for typ,op in enumerate((or_,and_)):
                if all(f[ix[op(x,z)]]==f[ix[op(y,z)]] for x,y in eq for z in X):
                    congr[typ].append((1+max(f),eq))
        obs=[(a,b) for b in range(n) for a in range(n) if d[b]>>a&1]
        for num in (1,2):
            for keys in combinations(obs,num):
                N+=1
                # Revert each key at its earliest strict successor if one exists.
                steps=[[] for i in d];V=Leaf(0o100644,b'x')
                for t,(a,b) in enumerate(keys):
                    k=str(t).encode()
                    if a!=b:steps[a].append(Plan((k,),(),()))
                    steps[b].append(put(k,V,Guard.ABSENT))
                    r=next((i for i in range(b+1,n) if d[i]>>b&1),None)
                    if r is not None:steps[r].append(delete(k,V))
                jobs=[compile_edits(s) for s in steps]
                code=Recovery(jobs,edges)
                tested={};changed={}
                for x in X:
                    p=compile_edits(job for i,job in enumerate(jobs) if x>>i&1)
                    tested[x]=set(p.roots);changed[x]=set(dict(p.updates()))
                    assert compose(p,code.repair(code.tag(x)))==code.target
                    T+=1
                for x in X:
                    for y in X:assert code.merge(code.tag(x),code.tag(y))==code.tag(x|y)
                for opts in congr:
                    best=min(size for size,eq in opts if all(changed[x]<=tested[y] and changed[y]<=tested[x] for x,y in eq))
                    assert best==len(code.rank)
print('partitions',P,'families',N,'repairs',T)
for lo,hi in [([2,1,4,8],[6,9,5,10]),([1,2,4,24],[11,22,5,31])]:
    z=complete(lo,hi)
    print('gap',lo,hi,z)
