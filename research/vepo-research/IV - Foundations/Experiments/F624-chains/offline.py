from itertools import product,combinations
from math import comb
cases=[(n,d,f) for n,d,x in [(6,1,2),(7,1,2),(5,2,1)] for f in range(x+1)]
def cost(n,d,f):
    return (1<<((n-1)*d))*(n*sum(comb(n,i) for i in range(f+1))+n*(4+2*(f+1))*(f+1)+n*4)
units=sum(cost(*c) for c in cases)+2000
assert units<=750000,units
def analyze(y,d,f):
    n=len(y)
    threshold=n-f
    possible=set()
    necessary=set(range(n))
    minimum=n+1
    for a in range(f+1):
        end=n-(a==0 and (y[0]^y[-1]).bit_count()!=d)
        z=[x^y[a] for x in y]
        p=[0]*n
        p[a]=1
        q=[1]*n
        for j in range(a+1,end):
            p[j]=max((p[i]+1 for i in range(max(a,j-f-1),j) if p[i] and not z[i]&~z[j]),default=0)
        if max(p)<threshold:continue
        minimum=min(minimum,n-max(p))
        for i in range(end-1,a-1,-1):
            q[i]=max((q[j]+1 for j in range(i+1,min(end,i+f+2)) if not z[i]&~z[j]),default=1)
        ranks={}
        for i in range(a,end):
            if p[i] and p[i]+q[i]-1>=threshold:
                possible.add(i)
                ranks.setdefault(p[i],[]).append(i)
        if max(p)>threshold:necessary.clear()
        else:necessary.intersection_update(v[0] for v in ranks.values() if len(v)==1)
    return minimum,possible-necessary
for n,d,f in cases:
    count=0
    for suffix in product(range(1<<d),repeat=n-1):
        y=(0,)+suffix
        ok=[]
        for h in range(f+1):
            for t in combinations(range(n),h):
                z=[x for i,x in enumerate(y) if i not in t]
                if sum((a^b).bit_count() for a,b in zip(z,z[1:]))!=(z[0]^z[-1]).bit_count():continue
                if 0 not in t and n-1 not in t and (z[0]^z[-1]).bit_count()<d:continue
                ok.append(set(t))
        expected=(len(ok[0]),set.union(*ok)-set.intersection(*ok)) if ok else (n+1,set())
        assert analyze(y,d,f)==expected
        count+=bool(ok)
    print(n,d,f,count)
y=[0,1,0,0,1,1]
assert analyze(y,1,1)==(1,set())
# Pilot 0 and extra stars 2,3, full answer differs from clean only at pair 0,1.
# Clean transition 4 with support {0} or {1}. Missing (1,4) variable.
def table(i,j):return ((i<4<=j) ^ ((i,j)==(0,1)))
for suspect in [0,1]:
    assert all(table(i,j)==(i<4<=j) for i,j in combinations(range(6),2) if suspect not in (i,j))
assert [0]+[int(table(0,j)) for j in range(1,6)]==y
print("unsafe pilot witnessed","units",units)
