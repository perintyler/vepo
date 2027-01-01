from opt632 import *
from itertools import permutations,combinations
def graphmap(mapping,O):
    S=[(0,())]
    ids={}
    def build(i,rows):
        if i==len(O):return 0
        t=O[i]
        A=defaultdict(list)
        for x,y in rows:A[int(bool(x&t)),int(bool(y&t))].append((x,y))
        k=t,tuple((a,b,build(i+1,R)) for (a,b),R in sorted(A.items()))
        if k not in ids:
            ids[k]=len(S)
            S.append(k)
        return ids[k]
    return S,build(0,list(mapping.items()))
def brute(mapping,O):
    U=union(O)
    @cache
    def ok(S,t):
        f={}
        for x,y in mapping.items():
            if f.setdefault(x&S,y&t)!=y&t:return False
        return True
    checked=0
    for n in range(len(O)+1):
        for seeds in combinations(O,n):
            for order in permutations(set(O)-set(seeds)):
                seen=union(seeds)
                checked+=1
                for b in order:
                    seen|=b
                    if not ok(seen,b):break
                else:return n,checked
def tiny():
    rng=Random(632)
    counts=Counter()
    for i in range(100):
        n=rng.randrange(2,7)
        O=[1<<j for j in range(n)]
        rng.shuffle(O)
        U=union(O)
        mapping={x:rng.randrange(U+1) for x in range(U+1) if rng.randrange(4)!=0}
        if not mapping:mapping[0]=0
        diag=graphmap(mapping,O)
        M=peel(diag,U,False)
        L=links(diag,M,Work())
        mincost,tried=brute(mapping,O)
        out=solve(L,Work())
        assert out.bit_count()==mincost
        for b in bits(M):
            diffs={a^c for a in mapping for c in mapping if not (a^c)&(~M|b) and (mapping[a]^mapping[c])&b}
            assert L[b]=={r for r in diffs if not any(s!=r and not s&~r for s in diffs)}
        counts['tried']+=tried
        counts[mincost]+=1
    print("tiny",counts)
if __name__=='__main__':tiny()
