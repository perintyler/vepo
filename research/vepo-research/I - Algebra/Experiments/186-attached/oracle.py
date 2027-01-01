from itertools import combinations,product
from random import Random
from guards import Guard,Leaf,compile_edits,put
from attached import History,choose
from progress import _bits
rng=Random(186)
cases=cuts=queries=0
for n in range(1,5):
    pairs=list(combinations(range(n),2))
    for sizes in product((1,2),repeat=n):
        m=sum(sizes)
        if m>4:continue
        jobs=[];offset=0
        for r in sizes:
            jobs.append(compile_edits(put(bytes([65+i]),Leaf(0o100644,b'v'),Guard.ABSENT) for i in range(offset,offset+r)))
            offset+=r
        for e in range(1<<len(pairs)):
            edges=[p for i,p in enumerate(pairs) if e>>i&1]
            h=History(jobs,edges)
            V=(1<<m)-1
            F=[x for x in range(1<<n) if all(not x>>j&1 or x>>i&1 for i,j in edges)]
            base={j:sum(h.groups[i] for i in _bits(j)) for j in F}
            prices={}
            for s in range(V+1):
                z=h.codec(s)
                images={}
                for j in F:
                    for check in range(V+1):
                        if base[j]&~check:continue
                        cuts+=1
                        assert cuts<=100000
                        tag=z.label(check,j)
                        k=base[j]|(check&s)
                        assert z.bypass(tag)==k
                        images[tag]=k
                assert len(set(images.values()))==len(images)==z.index.size
                prices[s]=z.index.size
                cases+=1
            coeff=prices.copy()
            for i in range(m):
                for s in range(V+1):
                    if s>>i&1:coeff[s]-=coeff[s^(1<<i)]
            truth=dict.fromkeys(coeff,0)
            for k in range(V+1):
                mandatory=k
                for a in base.values():
                    if a&~k==0:mandatory&=~a
                truth[mandatory]+=1
            assert coeff==truth
            values=[rng.randint(1,20) for _ in range(m)]
            for cap in sorted(set(prices.values())):
                (gain,bits),_=choose(h,values,cap)
                assert prices[bits]<=cap and gain==max(sum(values[i] for i in _bits(s)) for s,p in prices.items() if p<=cap)
                queries+=1
print(cases,cuts,queries)
