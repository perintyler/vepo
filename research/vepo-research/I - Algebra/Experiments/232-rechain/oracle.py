from rechain import chain
from localplan import network
from causal import Causal
from consider import insert,generators
from progress import _bits
from itertools import permutations,product
cases=decisions=lower=sent=stale=0
for n in range(1,5):
    for d in product(*(range(1<<i,2<<i) for i in range(n))):
        if any(d[i]&~mask for mask in d for i in _bits(mask)):continue
        for seq in permutations(range(n)):
            if any(seq.index(i)>seq.index(j) for j in seq for i in _bits(d[j])):continue
            for t in product(range(n),repeat=n):
                if any(v>1+max(t[:j],default=-1) for j,v in enumerate(t)):continue
                z=chain(d,t,seq)
                c=Causal(d,t,[seq])
                assert insert(d,z.local)==z.order
                assert sorted(z.foreign)==sorted((i,j) for i,j in generators(z.order) if t[i]!=t[j])
                assert c.cost>=z.price==Causal(z.order,t,[seq]).cost
                lower+=c.cost>z.price
                actors=network(z.order,t,seq)
                prefix=sends=0
                packets=[]
                for j in seq:
                    for v in seq:
                        may=actors[t[v]].ready(v)
                        assert not may or (not prefix>>v&1 and not z.order[v]&~(prefix|1<<v))
                        stale+=1
                    for ch,mask in reversed(packets):
                        actors[ch[1]].receive(ch,mask)
                    packets=[]
                    for v in seq:
                        assert actors[t[v]].ready(v)==(not prefix>>v&1 and not z.order[v]&~(prefix|1<<v))
                        decisions+=1
                    prefix|=1<<j
                    packets=list(actors[t[j]].complete(j).items())
                    sends+=len(packets)
                assert sends==z.price
                cases+=1
                sent+=sends
    print(n,cases,lower,sent,decisions,stale,flush=True)
