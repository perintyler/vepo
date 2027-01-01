"""Exact check of the pairwise-intersection extension only."""
from itertools import combinations,product
names='xh yzuH'.replace(' ','')
sizes=dict(zip(names,[1,2,1,1,1,2]))
bounds=['xh','xyz','yzu','uH']
rows=['xh','yzh','ux','Hyz','uH']
def ok(col):
    return len(col)<=3 and sum(sizes[i] for i in col)<=3
assert all(ok(b) for b in bounds)
def valid(assign):
    active=set()
    for row in rows:
        for x in row:
            active.symmetric_difference_update([x])
            for k in range(5):
                if not ok([y for y in active if k in assign[y]]): return False
    assert not active
    return True
pairs=list(combinations(range(5),2))
# First two intersecting pairs can always be renamed to these.
count=0
for tail in product(pairs,repeat=4):
    a=dict(zip(names,[(0,1),(0,2),*tail]))
    if not all(len(set(a[x])&set(a[y]))==1 for b in bounds for x,y in combinations(b,2)): continue
    count+=1
    assert not valid(a)
print('normalized templates rejected',count)
# Relax only the extra invariant. Does a real labeling remain?
for tail in product(pairs,repeat=5):
    a=dict(zip(names,[(0,1),*tail]))
    if valid(a):
        print('unrestricted feasible',a)
        break
else: raise AssertionError
