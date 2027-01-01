from itertools import combinations
from collections import Counter
units=0
def charge(n=1):
    global units
    assert units+n<=600000
    units+=n

def tail(n):
    return (0,4,5 if n==5 else 8)[n%3]
def groups(n):
    start=n-tail(n)
    for g in range(0,start,3):
        yield tuple(tuple(3*g+3*e+i for e in range(3) if e!=i)+(3*g+4*i,) for i in range(3))
    base=3*start
    if tail(n)==4:
        yield tuple(tuple(base+x for x in row) for row in ((3,6,9),(1,7,10),(2,5,8),(0,4,11)))
    if tail(n) in (5,8):
        sched=('012 304 314 423 012' if tail(n)==5 else '012 102 013 342 345 467 576 657')
        count=Counter()
        block=[]
        for row in sched.split():
            files=[]
            for e in map(int,row):
                files.append(base+3*e+count[e])
                count[e]+=1
            block.append(tuple(files))
        yield tuple(block[:4])
        yield tuple(block[4:])

def records(n):
    rows=[]
    pairs=set()
    for block in groups(n):
        for i,j in combinations(range(len(block)),2):
            a,b=block[i][j-1],block[j][i]
            assert a//3!=b//3
            pairs.add(tuple(sorted((a,b))))
        rows.extend(block)
    assert len(rows)==n and sorted(sum(rows,()))==list(range(3*n))
    assert len(set(sum(tuple(pairs),())))==2*len(pairs)
    assert all(len({v//3 for v in row})==3 for row in rows)
    return rows,pairs

from functools import cache
from itertools import permutations,product

templates={}
for n in (3,4,5,7,8):
    a,p=records(n)
    b,q=records(n+1)
    x=[{f//3 for f in row} for row in a]+[set()]
    y=[{f//3 for f in row} for row in b]
    w=[[len(old&new) for old in x] for new in y]
    @cache
    def opt(mask):
        charge()
        if not mask:return 0
        i=n+1-mask.bit_count()
        return max(w[i][j]+opt(mask^(1<<j)) for j in range(n+1) if mask>>j&1)
    def choices(mask,perm):
        charge()
        if not mask:
            yield perm
            return
        i=len(perm)
        for j in range(n+1):
            if mask>>j&1 and w[i][j]+opt(mask^(1<<j))==opt(mask):
                yield from choices(mask^(1<<j),perm+(j,))
    full=(1<<(n+1))-1
    selected=None
    hits=0
    for perm in choices(full,()):
        charge()
        fixed={f:g for i,j in enumerate(perm) if j<n for f in b[i] for g in a[j] if f//3==g//3}
        assert len(fixed)==opt(full)
        opts=[]
        for e in range(n):
            opts.append([t for t in permutations(range(3*e,3*e+3))
                         if all(fixed.get(3*e+i,v)==v for i,v in enumerate(t))])
        for mapping in product(*opts):
            charge()
            hits+=1
            f=sum(mapping,())+tuple(range(3*n,3*n+3))
            links={tuple(sorted((f[i],f[j]))) for i,j in q}
            score=(len(p^links),sum(i!=j for i,j in enumerate(perm)),perm,f)
            if selected is None or score<selected:selected=score
    changes,_,perm,f=selected
    moves=3*n-opt(full)
    templates[n]=perm,f,moves,changes
    print(n,hits,templates[n],units,flush=True)

def snapshot(n,r,f):
    a,p=records(n)
    return {f[x]:r[i] for i,row in enumerate(a) for x in row},{tuple(sorted((f[i],f[j]))) for i,j in p}
r=list(range(3))
f=list(range(9))
for n in range(3,126):
    charge(10*n)
    old,p=snapshot(n,r,f)
    h=min(n-tail(n),n+1-tail(n+1))
    perm,assign,moves,price=templates[n-h]
    r.append(n)
    f.extend(range(3*n,3*n+3))
    r[h:]=[r[h+j] for j in perm]
    f[3*h:]=[f[3*h+i] for i in assign]
    new,q=snapshot(n+1,r,f)
    assert sorted(r)==list(range(n+1))
    assert all(f[i]//3==i//3 for i in range(len(f)))
    assert sum(new[i]!=j for i,j in old.items())==moves
    assert len(p^q)==price
print('charged incl replay',2*units)
