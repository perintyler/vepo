from fractions import Fraction as Q
from itertools import product
from round_plan import _levels,_profile
from math import ceil
used=0
def levels(t):
    return [1<<j for j in range(t.bit_length()) if 16<<j<=t]
def test(t,P,kind,mode):
    global used
    n=t*P+1
    ds=levels(t)
    used+=(3+3*len(ds))*n*n
    assert used<=860000
    adj=[[] for _ in range(n)]
    W=0
    w={}
    for i in range(1,n):
        j=[i-1,(i-1)//2,0 if i<t//2 else i-1,i-1 if i%8==0 else i//8*8][kind]
        v=(1,1+100*(i%8==0),1+(i*19+3)%29)[mode]
        w[i,j]=w[j,i]=v
        W+=v
        adj[i].append(j)
        adj[j].append(i)
    def orient(r):
        p=[None]*n
        order=[r]
        for i in order:
            for j in adj[i]:
                if p[i]!=j:
                    order.append(j)
                    p[j]=i
        return p,order,_levels(p)[1]
    light={d:set() for d in ds}
    for r in range(n):
        dist=orient(r)[2]
        for d in ds:
            if sum(x<=d for x in dist)<=2*d*P:light[d].add(r)
    valid=cnt=0
    for r in range(n):
        if any(r in L and len(L)*t<4*d*n for d,L in light.items()):continue
        valid+=1
        par,order,depth=orient(r)
        change=set()
        def parts(h):
            cost=[0]*h
            for x in order[1:]:cost[depth[x]%h]+=w[x,par[x]]
            q=min(range(h),key=cost.__getitem__)
            label={r:r}
            for x in order[1:]:
                label[x]=x if depth[x]%h==q else label[par[x]]
            return label
        # Truncate once at the largest checked dyadic depth.
        change.update(set(parts(ds[-1]).values())-{r})
        for d,L in light.items():
            if r not in L:continue
            h=max(1,d//2)
            label=parts(h)
            count={}
            for x in L:count[label[x]]=count.get(label[x],0)+1
            assert max(count.values())<=2*d*P
            have=count.pop(r)-1
            picks=[]
            for x in sorted(count,key=lambda x:Q(w[x,par[x]],count[x])):
                picks.append(x)
                have+=count[x]
                if have>=2*d*P:break
            assert have>=2*d*P
            assert sum(w[x,par[x]] for x in picks)*h*len(L)<=4*d*P*W
            change.update(picks)
        new=[r if x in change else par[x] for x in range(n)]
        assert _profile(_levels(new)[1],P)[0]<=t
        cnt+=sum(w[x,par[x]] for x in change)
    assert valid*2>=n and cnt*t<=valid*W*(32+16*len(ds))
    return valid
cases=[(16,3,i,j) for i,j in product(range(4),range(3))]
cases+=[(32,2,i,j) for i,j in product(range(4),range(2))]
cases+=[(64,1,i,2) for i in range(4)]
assert sum((3+3*len(levels(t)))*(t*p+1)**2 for t,p,i,j in cases)<=860000
for case in cases:print(case,test(*case))
print("units",used)

