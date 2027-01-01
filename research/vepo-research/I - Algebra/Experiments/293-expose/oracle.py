from itertools import product,combinations
from pooled import profiles
from expose import probe_three, expose, Gate
from random import Random
for k,n in ((1,2),(1,3),(2,3)):
    table=[]
    for bits in product(range(2),repeat=k+n):
        even=sum(bits[k:])%2==0
        if any(bits[:k]) or even:table.append((even,*bits))
    actual=profiles(table,3)
    want=tuple(sorted([(n,n,n,n),(n,n+k,k,k),(n+k,k,k,k)]))
    assert actual==want,(actual,want)
    print(k,n,len(table),actual)
rng=Random(293)
total=0
for _ in range(200):
    points=[]
    for j in range(5):
        x,y,z=rng.choices(range(9),k=3)
        points.append((x,y,z,z))
    for a,b,e in product(range(6),repeat=3):
        assert probe_three(points,(a,b,e))==any(x<=a and y<=b and z<=e for x,y,z,_ in points)
        total+=1
print('price comparisons',total)
# Brute force every assignment and restriction on small parity-address inputs.
cases=0
for s,b,shares in ((2,1,2),(2,2,1),(3,1,1)):
    gate=Gate(1,s,b,shares,1)
    keys=[('pad',0),('pad',1)]
    for d in range(s):
        for path in product(range(2**b),repeat=d):
            if d==s-1:keys.extend(('leaf',path,i) for i in range(shares))
            else:keys.extend(('address',path,j,i) for j in range(b) for i in range(shares))
    for q in range(shares):
        for subset in combinations(keys,q):
            for values in product(range(2),repeat=q):
                fixed=dict(zip(subset,values))
                inputs=[p for p in keys if p not in fixed]
                vals=[]
                for mask in range(1<<len(inputs)):
                    data=fixed|{p:mask>>i&1 for i,p in enumerate(inputs)}
                    reads=[]
                    def read(p):
                        reads.append(p)
                        return data[p]
                    vals.append(int(gate.accepts(read)))
                    assert len(set(reads))==len(reads)==gate.fallback
                    cases+=1
                for j in range(len(inputs)):
                    for m in range(len(vals)):
                        if m>>j&1:vals[m]-=vals[m^(1<<j)]
                assert max(m.bit_count() for m,x in enumerate(vals) if x)>=gate.fallback-q
print('restricted tree inputs',cases)
