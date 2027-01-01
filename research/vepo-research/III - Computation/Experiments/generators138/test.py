from itertools import combinations,product
from collections import Counter,defaultdict
from math import comb
import sys
print(sys.version)
ct=Counter()
def bits(x):
    while x:
        yield x&-x
        x&=x-1
def partition(p,k):
    q,r=divmod(p,k)
    size=[q+1]*r+[q]*(k-r)
    assert sum(size)==p
    total=Counter()
    H=list(range(1<<p))
    solved=[0]*len(H)
    offset=0
    for b in size:
        block=((1<<b)-1)<<offset
        offset+=b
        pending={block:H}
        calls=set()
        while pending:
            jobs=defaultdict(list)
            for paths,idx in pending.items():
                assert paths and paths not in calls
                calls.add(paths)
                total['calls']+=1
                for i in idx:
                    assert ct['actions']<2999990
                    ct['actions']+=1
                    total['submitted']+=paths.bit_count()
                    bad=paths&~i
                    if bad:
                        x=bad&-bad
                        assert not x&solved[i]
                        solved[i]|=x
                        total['failure']+=1
                        if paths^x:jobs[paths^x].append(i)
                    else:
                        assert not solved[i]&paths
                        solved[i]|=paths
                        total['success']+=1
            pending=jobs
        assert len(calls)==(1<<b)-1
    assert all(x==(1<<p)-1 for x in solved)
    assert total['failure']==p*(1<<(p-1))
    assert total['success']==sum((1<<p)-(1<<(p-b)) for b in size)
    assert total['calls']==(k+r)*(1<<q)-k
    assert total['submitted']==sum((1<<p)*b*(3*b+5)//8 for b in size)
    return total
for p in range(1,12):
    for k in range(1,p+1):
        total=partition(p,k)
        if p in (6,10):print(p,k,total)
print(ct)
def encode(s):return sum(1<<(int(i)-1) for i in s)
D=set(1<<i for i in range(6))|{encode(str(i)+str(j)) for i,j in combinations(range(1,7),2) if (i,j) not in ((1,2),(4,5))}|set(map(encode,['123','456','134','146']))
assert {x|y for x,y in product(D|{0},repeat=2) if not x&y}==set(range(64))
start={x for x in D if any((x|y)==63 for y in D)}
assert start==set(map(encode,['123','456']))
for x in start:
    h=next(h for h in range(64) if not x&~h and not any(x|y==h for y in D|{0}))
    print(format(x,'06b'),format(h,'06b'))

