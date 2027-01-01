from controlset import minimum,impose
from consider import contains
from itertools import permutations, product,combinations
from progress import _bits
def orders(n):
    for cells in product(range(3),repeat=n*(n-1)//2):
        ds=[1<<i for i in range(n)]
        it=iter(cells)
        for j in range(n):
            for i in range(j):
                v=next(it)
                if v==1:ds[j]|=1<<i
                if v==2:ds[i]|=1<<j
        if any(ds[i]&~ds[j] for j in range(n) for i in _bits(ds[j])):continue
        paths=[]
        for seq in permutations(range(n)):
            x=0
            for i in seq:
                x|=1<<i
                if ds[i]&~x:break
            else:paths.append(seq)
        yield ds,set(paths)
tests=probes=saved=calls=0
for n in range(1,5):
    family=list(orders(n))
    for base,paths in family:
        words={}
        for seq in paths:
            for k in range(n+1):
                for w in combinations(seq,k):
                    words.setdefault(w,set()).add(seq)
        for target,ok in family:
            if not ok<=paths:continue
            z=minimum(base,[target])
            optimum=min(len(w) for w,allowed in words.items() if allowed<=ok)
            probes+=len(words)
            assert z.exact and len(z.word)==optimum and words[z.word]<=ok
            assert contains(impose(base,z.word),target)
            tests+=1
            saved+=optimum<z.direct
            calls+=z.calls
print(tests,probes,saved,calls)
