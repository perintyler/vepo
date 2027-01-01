from streams import Stream,overhead
from itertools import combinations_with_replacement, permutations, product
from collections import Counter
def states(f,n):
    return [(i,x) for i,g in enumerate(f) for x in range(1<<n) if x&g==g]
def valid(X,words,b):
    for i,k in enumerate(b):
        seen={}
        for (a,x),v in zip(X,words):
            now=(a,x&((1<<i)-1))
            if seen.setdefault(v>>(b[-1]-k),now)!=now:return False
    return True
tests=tries=merges=0
for n in (1,2,3):
    batches=[1<<j for j in range(n)]
    for top in range(1<<n):
        f=(0,top)
        X=states(f,n)
        for b in combinations_with_replacement(range(1,n+3),n+1):
            ok=overhead(f,batches,b)==0
            need={s:1 for s in X}
            for i in reversed(range(n)):
                group=Counter()
                for (a,x),z in need.items():group[a,x&((1<<i)-1)]+=z
                need={s:(z-1)//(1<<(b[i+1]-b[i]))+1 for s,z in group.items()}
            assert ok==(sum(need.values())<=1<<b[0])
            if len(X)<=5 and b[-1]<=3:
                brute=False
                for words in permutations(range(1<<b[-1]),len(X)):
                    tries+=1
                    if valid(X,words,b):
                        brute=True
                        break
                assert brute==ok
            tests+=1
            if not ok:continue
            z=Stream(f,max,batches,b)
            word={s:z.encode(*s,b[-1]) for s in X}
            assert valid(X,word.values(),b)
            for w in range(b[0],b[-1]+1):
                get=lambda a,x:word[a,x]>>(b[-1]-w)
                for (a,x),(c,y) in product(X,repeat=2):
                    assert z.merge(get(a,x),get(c,y),w)==get(max(a,c),x|y)
                    merges+=1
            assert tries<200000 and merges<200000
print(tests,tries,merges)
