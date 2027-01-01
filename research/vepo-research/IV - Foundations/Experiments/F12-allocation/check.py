from itertools import combinations_with_replacement
from collections import Counter
from fractions import Fraction
from test_allocation import binary_independent
from allocation import sequential, recruit, compress, value
from capacity import plans, bits, diagnose
from math import comb

if not __debug__: raise RuntimeError
metrics=Counter()
for columns in combinations_with_replacement(range(1,8),5):
    # All 3-bit nonzero columns include the reduced binary incidence of K4 minus one edge.
    legal={m for m in range(32) if binary_independent(columns,m)}
    rank=[max(x.bit_count() for x in legal if x&m==x) for m in range(32)]
    for b in range(1,5):
        opt=plans(legal,[1]*b)
        for x in range(32):
            expected=min((x^y).bit_count()+sum(min(1<<j,rank[y]) for j in range(b))
                         for y in range(32) if y&x==y)
            assert expected==max(p.bit_count() for p in opt if p&x==p)
            metrics["rank"]+=1
        values=[3,7,2,9,1]
        scenarios=[(1,15),(3,19),(2,29)]
        f=[sum(mass*max(value(p,values) for p in opt if p&m&x==p)
               for mass,m in scenarios) for x in range(32)]
        for x in range(32):
            for i in bits(31^x):
                for j in bits(31^(x|i)):
                    assert f[x|i]+f[x|j]>=f[x]+f[x|i|j]
                    metrics["diminishing"]+=1
        history=recruit(values,b,legal.__contains__,scenarios,3)
        chosen=0
        for t,(i,total) in enumerate(history,1):
            chosen|=1<<i
            assert total==f[chosen]
            assert total>=max(f[m] for m in range(32) if m.bit_count()<=t)*(1-Fraction(t-1,t)**t)
            metrics["recruit"]+=1

for b in range(3,11):
    blocks=[]
    weights=[]
    for i in range(1,b+1):
        count=1<<(b-i)
        blocks.append(((1<<count)-1)<<len(weights))
        weights.extend([Fraction(1,i*count)]*count)
    for values in (weights,[1]*len(weights)):
        for k in range(1,b+1):
            pool,score,waves=compress(blocks,values,k)
            assert sum(map(len,waves))==b and len(waves)<=k
            assert value(pool,values)==score
            if k>=2:
                assert 2*b.bit_length()*score>=(min(k-1,b.bit_length()))*sum(values)
                if values[0]==1: assert score*7>=5*sum(values)
            for bad in [0,*bits(pool)]:
                def observe(tests):
                    assert all(not m&~pool and any(m&x==m for x in blocks) for m in tests)
                    return [int(bool(m&bad)) for m in tests]
                assert diagnose(waves,observe)==bad
                metrics["diagnoses"]+=1
    print("harmonic",b,"sequential",sum(weights),"two",compress(blocks,weights,2)[1])
print(metrics)
assert metrics.total()<3_000_000
