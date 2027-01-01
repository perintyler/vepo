from functools import cache
from math import inf,ceil
checks=0
@cache
def H(d,k,x):
    global checks
    if not d:return inf
    if not k:return x+1
    checks+=x+1
    return max(q+min(H(d-1,k,x+1-q),H(d,k-1,x)) for q in range(1,x+2))
@cache
def V(y,k,x,s):
    global checks
    if not k:return inf if y==1 and not s else x+int(not s)
    if y==1:return inf
    checks+=x+1
    return max(q+min(V(y-1,k,x+1-q,True),V(y,k-1,x,s)) for q in range(1,x+2))

for d in range(1,6):
    for x in range(0,8):
        a=[H(d,k,x) for k in range(0,14)]
        print(d,x,a,'gap',''.join(str(a[k]-V(d+1,k,x,False)) for k in range(14)))
print(checks)
