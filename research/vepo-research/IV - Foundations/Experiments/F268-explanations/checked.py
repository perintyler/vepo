from itertools import permutations,product
from math import factorial,comb
from collections import Counter
import random
from explanations import recover,_prefixes
from passing import Panel
rng=random.Random(268)
sizes={2:1,4:4,6:64,8:1024,10:128,16:10,32:10,46:10}
reserved=sum(c*(factorial(n//2-1)**2+comb(n,n//2)+comb(n,n//2-1)-2+2*n if n<=10 else 6000) for n,c in sizes.items())
assert reserved<=630000
print('reserve',reserved)
count=0
def tick(k=1):
    global count
    assert count+k<=reserved
    count+=k

for n,c in sizes.items():
    labels=tuple(str(i) for i in range(n))
    a,b=labels[::2],labels[1::2]
    if n<=10:
        candidates=[(labels[0],)+sum(zip(u,v),())+(labels[-1],) for u,v in
                    product(permutations(b[:-1]),permutations(a[1:]))]
        assert len(candidates)==factorial(n//2-1)**2
    calls=Counter()
    if n<=10:masks=rng.sample(range(1<<(2*max(n-3,0))),c)
    else:masks=[rng.getrandbits(2*(n-3)) for _ in range(c)]
    for mask in masks:
        word=labels if n<=10 else sum(zip(rng.sample(a,len(a)),rng.sample(b,len(b))),())
        initial={}
        universe=frozenset(labels)
        for j,x in enumerate(word):
            key=frozenset((x,))
            earlier=j-(3 if j>=3 and mask>>(j-3)&1 else 1)
            later=j+(3 if j<n-3 and mask>>(j+n-3)&1 else 1)
            initial[key]=(word[earlier],x) if j else None
            initial[universe-key]=(x,word[later]) if j!=n-1 else None
        if n<=10:
            edges={e for e in initial.values() if e is not None}
            brute=set()
            for w in candidates:
                tick()
                if all(w.index(y)-w.index(x) in (1,3) for x,y in edges):
                    brute.update(frozenset(w[:i]) for i in range(1,n))
            assert brute==_prefixes(a+b,edges)
        asked=set()
        def reply(w):
            tick()
            s=frozenset(w[:w.index('|')])^set(a)
            assert s not in asked
            asked.add(s)
            if s in initial:return initial[s]
            options=[(x,y) for d in (1,3) for x,y in zip(word,word[d:]) if x not in s and y in s]
            return rng.choice(options) if options else None
        recovered=recover(a,b,'|',lambda batch:tuple(map(reply,batch)))
        assert recovered.word==word
        assert len(recovered.passed)==n+1
        assert len(recovered.sizes)<=2 and sum(recovered.sizes)==len(asked)
        calls[recovered.sizes]+=1
        if n<=10:
            assert asked==brute|initial.keys()
            strongest=Panel(a+b,('|',),recovered.passed).strongest()
            assert strongest.verify(*recovered.passed[:2],recovered.route)
        order=list(recovered.passed[0])
        for i in recovered.route.swaps:
            order[i],order[i+1]=order[i+1],order[i]
            s=set(order[:order.index('|')])^set(a)
            assert s==set(word[:len(s)])
        assert tuple(order)==recovered.passed[1]
    print(n,c,sorted(calls.items()))
print('total',count)
