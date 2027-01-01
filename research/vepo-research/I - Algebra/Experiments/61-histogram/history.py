from collections import Counter
from git_line_order import lines,load
from trace_product import factor_counts,histogram
def fixture(words,c,w):
    a,b,d,e=words
    original=Counter(words)
    simulated=Counter(x+y for x in (a,b) for y in (d,e))
    c.update(cases=1,positive_tokens=sum(len(x) for x in simulated),positive_factored=sum(map(len,words)),
             collisions=4-len(simulated))
    assert factor_counts(simulated,histogram(Counter((d,e))),work=w)==(Counter((a,b)),Counter((d,e)))
    l,m,n,p=sorted(map(len,words))
    if l+p!=m+n:
        c['length_reject']+=1
        return
    profiles=[Counter((j,j+diff)) for diff in sorted({m-l,n-l}) for j in range(l+1)]
    amount=(l+m+n+p+4)*len(profiles)
    if c['reserved']+amount>900000:
        c['skip']+=1
        return
    c['reserved']+=amount
    good=0
    for h in profiles:
        c['attempts']+=1
        result=factor_counts(original,h,work=w)
        if result:
            x,y=result
            assert Counter(a+b for a in x for b in y)==original
            good+=1
    c['splits']+=good
    c['factorable']+=bool(good)

ids,_,regular,_,source=load()
print(ids[-1],source)
c=Counter()
w=Counter()
for path,versions in sorted(regular.items()):
    for block in zip(versions,versions[1:],versions[2:],versions[3:]):
        inputs=[s for _,s in block]
        if not all(inputs) or max(map(len,inputs))>10000 or len(set(inputs))<4:
            continue
        n=sum(map(len,inputs))
        if c['bytes']+n>2000000:
            continue
        c['bytes']+=n
        words=tuple(tuple(lines(s)) for s in inputs)
        if max(map(len,words))>160:
            continue
        fixture(words,c,w)
print(c,w)
