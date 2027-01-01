from partitions import saturated, recover
from itertools import combinations,product
from functools import reduce,cache
from operator import or_

if not __debug__: raise RuntimeError
def profiles(n,a=1):
    if n==0: yield ()
    for k in range(a,n+1):
        for tail in profiles(n-k,k): yield (k,)+tail

# Independent exact cover search on all code subsets, testing the
# defining path-level condition directly.
def brute(b):
    top=(1<<b)-1
    choices={}
    for mask in range(1,1<<(top-1)):
        group=[x for x in range(1,top) if mask>>(x-1)&1]
        if all(group==[u] or any(x&~u for x in group) for u in range(top)):
            choices.setdefault(len(group),[]).append(mask)
    @cache
    def solve(left,sizes):
        if not sizes: return not left
        return any(solve(left^x,sizes[1:]) for x in choices.get(sizes[0],[]) if x&left==x)
    return lambda sizes:solve((1<<(top-1))-1,sizes)

jobs=0
for b in (3,4,5):
    top=(1<<b)-1
    if b<=4: oracle=brute(b)
    yes=no=0
    for sizes in profiles(top-1):
        rows=saturated(b,sizes)
        if b<=4: assert (rows is not None)==oracle(sizes)
        if rows is None:
            no+=1
            continue
        yes+=1
        assert tuple(map(len,rows))==sizes
        assert set(sum(rows,()))==set(range(1,top))
        for group in rows:
            if len(group)==1: assert group[0].bit_count()==b-1
            else: assert reduce(or_,group)==top
        labels={x:i%2 for i,g in enumerate(rows) for x in g}
        for u in (range(top) if b<=4 else [0,top-1]):
            def callback(q):
                if u in q: return None
                return {x:labels[x] for x in q}
            lost,xs,direct=recover(rows,callback)
            assert u==lost and xs=={x:v for x,v in labels.items() if x!=u}
            assert len(direct)==top-1-(2**u.bit_count()-1)
            jobs+=1
    print("bits",b,"feasible",yes,"rejected",no)
for b in range(3,12):
    for excesses in profiles(b-2):
        sizes=(1,)*b+tuple(e+2 for e in excesses)
        sizes+=(2,)*(((1<<b)-2-sum(sizes))//2)
        groups=saturated(b,sizes)
        assert tuple(map(len,groups))==sizes
        assert set(sum(groups,()))==set(range(1,(1<<b)-1))
        assert all(reduce(or_,g)==(1<<b)-1 for g in groups[b:])
        jobs+=1
print("traces plus tree constructions",jobs)
groups=saturated(3,(2,2,2))
print("example",groups)
def lost_six(q):
    return None if 6 in q else {x:0 for x in q}
print(recover(groups,lost_six))
def lost_pair(q):
    return None if (2 in q or 4 in q) else {x:0 for x in q}
assert recover(groups,lost_pair)==recover(groups,lost_six)
print("two-loss alias 2+4 versus 6")
