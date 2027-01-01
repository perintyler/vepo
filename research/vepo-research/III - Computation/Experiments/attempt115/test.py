from functools import cache
@cache
def A(n,d,k):
    if n<=k or d==0:return 0
    if k==1:return n-1
    return min(max(q-1+A(n-q,d-1,k),A(n-q,d,k-1)) for q in range(1,n+1))

from itertools import product
from math import inf
from collections import Counter
stats=Counter()
@cache
def full(u,h,d,k):
    if not (u+h):return ((0,0),)
    if not k:return ()
    if not d or not u:return ((0,0),)
    points=set()
    for count in range(1,u+h+1):
        for w in product((0,1),repeat=count): # 1 unknown
            a=sum(w)
            if a>u or count-a>h:continue
            cases=[full(u-a,h-(count-a),d,k-1)]
            seen=0
            for i,x in enumerate(w):
                if x:
                    seen+=1
                    cases.append(tuple((p+count-1,q+i) for p,q in full(u-seen,h+seen-1,d-1,k)))
            stats['branches']+=len(cases)
            for seq in product(*cases):
                stats['combinations']+=1
                points.add((max(x for x,y in seq),max(y for x,y in seq)))
    return tuple(sorted((x,y) for x,y in points if all((i,j)==(x,y) or i>x or j>y for i,j in points)))
@cache
def f(n,d,k):
    if not n:return 0
    if not k:return 10**9
    if not d or n<=k:return 0
    return min(max(q-1+f(n-1,d-1,k),f(n-q,d,k-1)) for q in range(1,n+1))

first=True
for n in range(1,9):
    for d in range(n+1):
        for k in range(1,n+1):
            vals=full(n,0,d,k)
            assert vals[0][0]==f(n,d,k) and vals[-1][1]==A(n,d,k),(n,d,k,vals)
            if first and len(vals)>1:
                print('conflict',n,d,k,vals,flush=True)
                first=False
    print('through',n,stats,flush=True)
    if sum(stats.values())>500000:break
assert sum(stats.values())<3000000
print('seven',full(7,0,3,2))

