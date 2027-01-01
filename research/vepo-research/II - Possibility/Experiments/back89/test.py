from back import *
from random import Random
rng=Random(8901)
cases=0
for n in range(1,8):
    for _ in range(25):
        N=rng.randrange(2,10)
        m=[rng.randrange(1<<n) for _ in range(N)]
        g=[[(rng.randrange(N),rng.choice([0]+[s*b.bit_length() for b in bits(mask) for s in [-1,1]])) for _ in range(rng.randrange(5))] for mask in m]
        d=Back(n)
        out=d.backward(g,m)
        seen=[]
        for r,f in enumerate(out):
            traces=[]
            for x in range(1<<n):
                mask=direct(x,r,g,m)
                assert d.value(x,f)==mask
                traces.append((mask,x&mask))
                cases+=1
            assert d.count(f)==len(set(traces))<<n
            seen.append(traces)
        for i,a in enumerate(seen):
            for j,b in enumerate(seen):
                assert d.refines(out[i],out[j])==(len(set(zip(a,b)))==len(set(a)))
print('exhaustive roots and assignments',cases)
for tag in ['604','513','615','402']:
    n,nodes,matrix,values,r=json.loads((Path(sys.argv[1])/(tag+'.json')).read_bytes())
    d=Back(n)
    d.node=nodes
    d.unique={tuple(v):i for i,v in enumerate(nodes) if i>=2}
    remain=sum(v for f,v in zip(matrix,values) if not d.refines(matrix[r],f))
    print(tag,remain,remain/values[r])
