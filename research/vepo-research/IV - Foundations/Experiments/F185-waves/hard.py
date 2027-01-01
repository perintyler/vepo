from functools import cache
from itertools import product, combinations
from fractions import Fraction as Q
X=list(product(range(2),repeat=4))
def f(x):return x[0]*x[1] or x[2]*x[3]
def cat(x):return x[0]*x[1]+x[2]*x[3]
steps=0
def spend(n=1):
    global steps
    assert steps+n<=200000
    steps+=n
def dual(R,weights):
    def mass(x):
        return Q(weights[cat(x)],[4,4,1][cat(x)]) if sum(x)==2+cat(x) else 0
    @cache
    def go(sub,free,r):
        if len(set(map(f,sub)))==1:return 0
        if not r:return 10000
        best=10000
        for k in range(1,len(free)+1):
            for S in combinations(free,k):
                d={}
                spend()
                for x in sub:d.setdefault(tuple(x[i] for i in S),[]).append(x)
                val=k*sum(map(mass,sub))+sum(go(tuple(v),tuple(i for i in free if i not in S),r-1) for v in d.values())
                best=min(best,val)
        return best
    return go(tuple(X),tuple(range(4)),R)/sum(weights)
def cost(x,s):
    u,p,i,j=s
    a,b,c,d=[x[2*p+i],x[2*p+1-i],x[2*(1-p)+j],x[2*(1-p)+1-j]]
    if u=='P':return 2 if a*b else 4
    if u=='S':return 2+a+c
    if not a:return 2+c
    if u=='L':return 2 if b else 4
    if u=='B':return 3+(1-b)*c
    return 2 if b else 3+c
def schedules(types):
    return list(dict.fromkeys(tuple(cost(x,s) for x in X) for s in product(types,range(2),range(2),range(2))))
for R,weights,w,types in [(1,[1,0,0],4,''),(2,[2,0,1],Q(10,3),'PS'),(3,[2,1,0],Q(37,12),'LB'),(4,[1,0,0],3,'D')]:
    print('dual',R,dual(R,weights),w)
    if not types:continue
    rows=schedules(types)
    for u in types:
        a=schedules(u)
        print('orbit',u,len(a),[max(Q(sum(row[i] for row in a),len(a)) for i,x in enumerate(X) if cat(x)==j) for j in range(3)])
    for first in range(2):
        r=schedules(types[first])
        if len(types)==1:break
        second=schedules(types[1-first])
        peak=max((Q(sum(v),len(v))+2*Q(sum(z),len(z)))/3 for v,z in zip(zip(*r),zip(*second)))
        print('mix',types[first],peak)
print('branch counts',steps)
