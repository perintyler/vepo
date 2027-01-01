from collections import Counter
from itertools import product
from trace_pairs import Cell, discover, _batch
if not __debug__:raise RuntimeError
events=Counter(reserve=12000)
def tick(key,n=1):
    if events.total()+n>190000:raise RuntimeError(events)
    events[key]+=n

def trial(n,cs,allowed):
    rounds=[]
    def probe(xs):
        tick("call",len(xs))
        rounds.append(len(xs))
        return tuple(next(c for c in cs if x&c.mask==c.value) for x in xs)
    ans=discover(n,probe,possible=allowed)
    assert set(ans)==set(cs) and sum(rounds)==len(cs)
    seen=bound=0
    while seen<len(cs):
        seen+=1 if allowed(seen+1) else 2
        bound+=1
    assert seen==len(cs) and len(rounds)<=bound
    return len(rounds)

def exhaustive(n):
    full=(1<<(1<<n))-1
    cells={}
    for a in product((0,1,2),repeat=n):
        mask=sum(1<<i for i,v in enumerate(a) if v!=2)
        val=sum(1<<i for i,v in enumerate(a) if v==1)
        label=sum(1<<j for j in range(1<<n) if j&mask==val)
        cells[label]=Cell(mask,val,label)
    def enumerate_all(rem,used):
        tick("state")
        if not rem:
            k=len(used)
            tick("partition")
            assert trial(n,used,lambda j:j%2==k%2)==(k+1)//2
            trial(n,used,lambda j:True)
            if n<=2:
                for s in range(1,1<<(1<<n)):
                    if s>>(k-1)&1:
                        trial(n,used,lambda j:(s>>(j-1))&1)
            return
        if n==4 and len(used)==5:return
        for m,c in cells.items():
            if m&rem==m and m&(rem&-rem):
                enumerate_all(rem^m,used+[c])
    enumerate_all(full,[])
    if n<=3:
        for rem in range(1,full+1):
            tick("residual")
            pts=[p for p in range(1<<n) if 1<<p&rem]
            excluded=[cells[1<<p] for p in range(1<<n) if p not in pts]
            xs=_batch(excluded,(1<<n)-1,len(pts)>1)
            assert len(set(xs))==min(2,len(pts)) and set(xs)<=set(pts)
            if len(pts)>1:
                for m,c in cells.items():
                    if m&rem==m and all(m>>x&1 for x in xs):
                        assert m==rem
    print("exhaustive",n,events["partition"],events.total(),flush=True)

for n in range(5):exhaustive(n)
for n,coords in ((100000,[5,99999,93,2,90000]),(80,list(range(80)))):
    mask=val=0
    cs=[]
    for i,j in enumerate(coords):
        bit=1<<j
        mask|=bit
        if i%2:val|=bit
        cs.append(Cell(mask,val^bit,i))
    cs.append(Cell(mask,val,len(coords)))
    print("chain",n,len(cs),[trial(n,cs,f) for f in (lambda j:True,lambda j:j%2==len(cs)%2,lambda j:j==len(cs))])
print(events,events.total())

