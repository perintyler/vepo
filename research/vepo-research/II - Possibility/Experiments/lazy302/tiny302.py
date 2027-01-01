from lazy302 import *
P={1:0,2:1,3:0,4:2,5:0}
rng=Random(302)
w=Work();actual=Counter()
for j in range(18):
    k=1+j%2;d=1+j%3
    limits={0:d,1:1,2:1}
    C=set()
    for _ in range(6):
        x,y,z=rng.sample(list(P),3)
        C.add(tuple(sorted(rng.choice([(-x,y),(-x,-z,y),(-x,y,z)]))))
    def ok(t):
        if len(set(t[::2]))!=d:return False
        if max(len({P[i+1]for i,a in enumerate(t)if a==b})for b in t)>k:return False
        return all(min(t[v-1]for v in c if v>0)<=max(t[-v-1]for v in c if v<0)for c in C)
    feasible=any(ok(t)for t in product(range(5),repeat=5))
    status,Q=solve302(P,sorted(C),limits,{i:(0,limits[p]-1)for i,p in P.items()},k,w,30)
    assert status==('sat'if feasible else 'unsat')
    actual[status]+=1
print("checked",actual,w)
