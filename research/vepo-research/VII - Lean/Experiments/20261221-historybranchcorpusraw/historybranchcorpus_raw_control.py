"""Check universal faithfulness via intersections of collision sets."""
from historybranchcorpus_bits_control import required,table,product,model


def support(n,d,a,raw):
    hard=all(t in a for s in d for t in range(2**n)
             if required(s,t) and (raw or s and t))
    return hard and (raw or not d or all(any((s^1<<i) in a for s in d) for i in range(n)))


def closures(n,order,gs,k):
    pairs,rows=table(n,order,gs)
    result={}
    for p in pairs:
        remaining=set(pairs)
        for r in rows:
            if p in r[k]:
                remaining&=r[k]
        result[p]=remaining
    return result


def check(n,order,gs,raw):
    forced=closures(n,order,gs,2 if raw else 1)
    count=strict=0
    for marks in product(range(3),repeat=2**n):
        d={s for s,r in enumerate(marks) if r==2}
        a={s for s,r in enumerate(marks) if r}
        need={p for p in forced if d.intersection(p)}
        seen={p for p in need if a.issuperset(p)}
        ok=all(forced[p]&seen for p in need)
        assert ok==support(n,d,a,raw)
        strict+=ok and not support(n,d,a,True)
        count+=1
    return count,strict


def run(where,build=False):
    for n in [1,2,3]:
        count,r=check(n,list(range(n+4)),[model(n,s) for s in range(2**n)],True)
        assert r==0
        print(count,"raw corpora at width",n)
