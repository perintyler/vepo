from itertools import combinations_with_replacement, permutations, product
from jointvotes import choices,minimize,prefixes
def monotone(n):
    for m in range(1<<(1<<n)):
        if all(not m>>x&1 or all(m>>(x|1<<i)&1 for i in range(n)) for x in range(1<<n)):
            yield m
def actual(terms, c,d,p,q):
    n=len(p)
    ans=set()
    for m in terms:
        if any((m>>x&1 and c&~x) or (not m>>x&1 and not d&~x) for x in range(1<<n)):continue
        vals=[next(i for i,x in enumerate(path) if m>>x&1) for path in [p,q]]
        ans.add((1<<vals[0])|(1<<(n+vals[1])))
    return ans
tests=profiles=conflicts=0
for n in range(1,4):
    terms=list(monotone(n))
    for seq in permutations(range(n)):
        x,y=prefixes(range(n)),prefixes(seq)
        rows=[]
        for c,d in product(range(1,1<<n),repeat=2):
            if c&~d:continue
            row=actual(terms,c,d,x,y)
            assert set(choices(c,d,x,y)[0])==row
            profiles+=1
            rows.append(row)
        for group in combinations_with_replacement(rows,3):
            best=min((a|b|c).bit_count() for a,b,c in product(*group))
            assert minimize(group)[0].bit_count()==best
            tests+=1
            conflicts+=best>sum(min(((a|b|c)&mask).bit_count() for a,b,c in product(*group)) for mask in ((1<<n)-1,((1<<n)-1)<<n))
print(profiles,tests,conflicts)
terms=list(monotone(4))
x,y=prefixes(range(4)),prefixes((1,0,3,2))
rows=[actual(terms,c,d,x,y) for c,d in [(2,2),(8,8),(1,5)]]
print(len(terms),min((a|b|c).bit_count() for a,b,c in product(*rows)),[min(((a|b|c)&m).bit_count() for a,b,c in product(*rows)) for m in (15,240)])
