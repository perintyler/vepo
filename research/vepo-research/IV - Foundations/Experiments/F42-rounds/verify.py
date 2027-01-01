from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
if not __debug__: raise RuntimeError
events=Counter(reserve=5000)
def tick(name):
    if events.total()>=190000:raise RuntimeError(events)
    events[name]+=1

def cost(h,r):
    a,b=divmod(h,r)
    return (r+b)*(1<<a)-r

def rank(bits,h):
    if not bits:return -1
    if not h:return 0
    half=1<<(h-1)
    l=rank(bits&((1<<half)-1),h-1)
    r=rank(bits>>half,h-1)
    return max(l,r)+(l==r)

for h in range(4):
    n=1<<h
    best=[(2*n,2*n)]*(h+1)
    for cut in range(1<<(2*n-2)):
        tick("cut")
        groups=defaultdict(int)
        for i in range(n):
            v=n+i
            while v>1 and not cut>>(v-2)&1:v//=2
            groups[v]|=1<<i
        d=max(rank(bits,h) for bits in groups.values())
        for j in range(d,h+1):
            best[j]=min(best[j],(cut.bit_count(),rank(groups[1],h)))
    assert best==[((1<<(h-j))-1,j) for j in range(h+1)]
    print("all edges",h,best,flush=True)

def tree(h,pad):
    rows=[]
    path=(1<<h)-1
    for i in range(1<<h):
        mask=0
        v=(1<<h)+i
        while v>1:
            if v%2:mask|=1<<(v//2-1)
            v//=2
        if pad:
            extra=h+1-mask.bit_count()
            mask|=((1<<extra)-1)<<path
            path+=extra
            assert mask.bit_count()==h+1
        rows.append(mask)
    assert len(set(rows))==len(rows)
    return tuple(rows)

@cache
def opt(rows,held,r):
    tick("state")
    if len(rows)==1 and held==rows[0]:return 0
    if not r:return 1000
    actions=set()
    for mask in rows:
        actions.update([mask]+[mask&prior for prior in actions])
    actions=sorted(a for a in actions if a&~held)
    best=len(rows) # ask every entire row
    for m in range(1,len(actions)+1):
        if m>=best:break
        for batch in combinations(actions,m):
            tick("batch")
            children=defaultdict(list)
            for mask in rows:
                result=held
                for probe in batch:
                    if probe&mask==probe:result|=probe
                # union determines exactly which probes succeeded
                children[result].append(mask)
            if len(children)==1 and held in children:continue
            worst=0
            for own,group in children.items():
                worst=max(worst,opt(tuple(group),own,r-1))
                if m+worst>=best:break
            best=min(best,m+worst)
    return best

for kind,H in (("tree",3),("padded",2),("chain",3)):
    for h in range(H+1):
        rows=tree(h,kind=="padded") if kind!="chain" else tuple((1<<i)-1 for i in range(1<<h))
        out=[opt(rows,0,r) for r in range(1,h+3)]
        want=[cost(h,r)+(kind=="padded") for r in range(1,h+3)]
        print(kind,h,out,events.total(),flush=True)
        assert out==want

for h in range(1,11):
    n=1<<h
    def cmp(q):
        tick("chain")
        return q+(n+q)//(q+1)-1
    print("two waves",h,min(map(cmp,range(n))),cost(h,2))
print(events,events.total())

