from functools import cache
from collections import Counter
from itertools import product
from trial_parts import E,D,W,seen
counts=Counter()
def step(k):
    assert counts.total()<5000000 and counts['state']<399999
    counts[k]+=1
def bits(m):
    return [i for i in range(6) if m>>i&1]
def endpoints(mask):
    a=0
    for i in bits(mask):
        for x in E[i]:a|=1<<x
    return a
def menu(i):
    a,b=E[i]
    yield 1<<a,W[a]
    yield 1<<b,W[b]
    yield (1<<a)|(1<<b),W[a]+W[b]-D[i]
@cache
def finish(mask,left,done):
    step('state')
    if not left:
        unseen=endpoints(mask)&~done
        assert all((endpoints(1<<i)&unseen).bit_count()<=1 for i in bits(mask))
        return sum(W[i] for i in bits(unseen)),len(bits(unseen))
    i=bits(left)[0]
    vals=[]
    for q,p in menu(i):
        step('branch')
        c,f=finish(mask,left^(1<<i),done|q)
        vals.append((c+p,f+q.bit_count()))
    return min(c for c,f in vals),min(f for c,f in vals)
def mask(earliest,k):
    z=0
    for g in range(3):
        if g==0 and k!='Z' or g==1 and k!='U' or g==2 and k=='U':
            z|=3<<(2*g)
        else:z|=1<<earliest[g]
    return z
def walk(hist,order):
    used={i for i,q,p in hist}
    seenpairs={i//2 for i in used}
    for i in range(6):
        g=i//2
        for q,p in menu(i):
            step('action')
            new=hist+[(i,q,p)]
            optimal=(q.bit_count()==2 if g==0 else q==1<<E[i][1])
            if i not in used and g not in seenpairs and optimal:
                walk(new,order|{g:i})
                continue
            if i in used or g not in seenpairs:
                kind='rejectH'
            elif g==0:
                kind='spendU' if optimal else 'rejectH'
            elif g==1:
                kind='wasteZ' if optimal else 'rejectH'
            else:kind='spendU' if optimal else 'rejectU'
            counts[kind]+=1
            for fill in product(range(2),repeat=3):
                first=[order.get(j,i if g==j else 2*j+fill[j]) for j in range(3)]
                step('fill')
                k=kind[-1];z=mask(first,k)
                assert all((z>>a)&1 for a,o,v in new)
                left=z;done=fee=files=0
                for a,o,v in new:
                    left&=~(1<<a);done|=o;fee+=v;files+=o.bit_count()
                value,f=finish(z,left,done)
                if kind.startswith('reject'):
                    assert fee+value>={'H':16,'U':17}[k],(kind,new,z)
                else:assert files+f>endpoints(z).bit_count(),(kind,new,z)
for first in product(*[(2*j,2*j+1) for j in range(3)]):
    for k,v,c in [('H',17,[2]),('U',17,[1]),('Z',13,[])]:
        L=mask(first,k)
        assert seen[L]==(1,v,c) and finish(L,L,0)==(v-sum(c),L.bit_count()+1)
walk([],{})
print(counts)

