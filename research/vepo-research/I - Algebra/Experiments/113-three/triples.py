from collections import Counter
from itertools import product,combinations
from random import Random
from reprice import share,compile_price
from surgery import Index
from choose import Choices
C=Counter()
def parts(n):
    if n==0:yield ();return
    for p in parts(n-1):
        for i in range(max(p,default=-1)+2):yield p+(i,)
for n in (3,4):
    words=list(parts(n))
    pairs=list(combinations(range(n),2))
    def le(p,q):
        return all(p[i]!=p[j] or q[i]==q[j] for i,j in pairs)
    def chains(p):
        yield ()
        for q in words:
            if p!=q and le(p,q):
                for t in chains(q):yield (q,)+t
    def build(chain):
        loc=list(range(n))
        edges=[]
        for k,p in enumerate(chain):
            for i,j in pairs:
                if p[i]==p[j] and loc[i]!=loc[j]:
                    edges.append((i,j,k))
                    loc=[loc[i] if a==loc[j] else a for a in loc]
        idx=Index(n,tuple(range(len(chain))),tuple(edges),None)
        answers=[next((k for k,p in enumerate(chain) if not le(p,v)),None) for v in words]
        valid=set()
        for mask in range(1<<len(pairs)):
            table={}
            for word,ans in zip(words,answers):
                row=tuple(word[i]==word[j] for k,(i,j) in enumerate(pairs) if (mask>>k)&1)
                if table.setdefault(row,ans)!=ans:break
            else:valid.add(mask)
        return idx,answers,valid
    instances=list(map(build,chains(tuple(range(n)))))
    from itertools import combinations_with_replacement
    from three import comparisons
    rng=Random(113)
    family=combinations_with_replacement(instances,3) if n==3 else (rng.choices(instances,k=3) for _ in range(1000))
    for triple in family:
        indices,answers,valid=zip(*triple)
        ok=set.intersection(*valid)
        best=min(map(int.bit_count,ok))
        for flag in (False,True):
            rows=comparisons(indices,greedy=flag)
            mask=sum(1<<pairs.index(tuple(sorted((i,j)))) for i,j,_ in rows)
            assert mask in ok
            assert len(rows)==best if not flag else len(rows)*6<=11*best
            if flag and len(rows)>best:
                if not C['miss']:print(indices,best,rows)
                C['miss']+=1
            for k,w in enumerate(words):
                for j in range(3):
                    assert answers[j][k]==min((r[j] for i,l,r in rows if w[i]!=w[l] and r[j]!=None),default=None)
        C.update(triples=1,subsets=1<<len(pairs),opt=best,greedy=len(rows))
print(C)
