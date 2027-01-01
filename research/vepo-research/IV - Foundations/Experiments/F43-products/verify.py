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


from itertools import product,combinations_with_replacement
def check(h,choices):
    tick("batch cut")
    cells=defaultdict(int)
    for i in range(1<<h):
        v=(1<<h)+i
        branch=set()
        while v>1:
            branch.add(v)
            v//=2
        cells[tuple(q in branch for q in choices)]|=1<<i
    assert any(len(choices)-sum(ans)>=(1<<(h-rank(bits,h)))-1 for ans,bits in cells.items())

for h in range(4):
    for m in range((2<<h)-1):
        for qs in combinations(range(2,2<<h),m):
            check(h,qs)
for m in range(1,10):
    for qs in combinations_with_replacement(range(2,8),m):
        check(2,qs)
print("cuts",events,flush=True)

def check_product(sig):
    rows=[0]
    for h,p in sig:
        width=max(rows).bit_length()
        rows=[v|(u<<width) for v in rows for u in tree(h,p)]
    assert len(set(rows))==len(rows)
    got=[]
    for r in range(1,4):
        found=opt(tuple(rows),0,r)
        large=sum(p and h>=r for h,p in sig)
        extra=max(large,int(any(p for _,p in sig)))
        want=sum(cost(h,r) for h,p in sig)+extra
        assert found==want,(sig,r,want,found)
        got.append(found)
    print("product",sig,got,events.total(),flush=True)

for sig in combinations_with_replacement(((0,1),(1,0),(1,1)),2):
    check_product(sig)
for sig in (((2,0),(1,0)),((1,0),(1,0),(1,0)),((2,0),(1,1)),((2,1),(1,0))):
    check_product(sig)
print(events,events.total())

