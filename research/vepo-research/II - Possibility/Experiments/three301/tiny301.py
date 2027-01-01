from domains301 import *
rng=Random(301)
w=Work()
P={1:0,2:1,3:0,4:2,5:0}
n=checked=contradict=0
for j in range(60):
    k=1+j%2
    C=set()
    for _ in range(5):
        x,y,z=rng.sample(list(P),3)
        C.add(tuple(sorted(rng.choice([(-x,y),(-x,-z,y),(-x,y,z)]))))
    d=1+j%3
    domains,why=domain(P,sorted(C),{0:d,1:1,2:1},k,w)
    contradict+=int(domains is None)
    for t in product(range(5),repeat=5):
        n+=1
        if len(set(t[::2]))!=d:continue
        if max(len({P[i+1]for i,a in enumerate(t)if a==b})for b in t)>k:continue
        if any(min(t[v-1]for v in c if v>0)>max(t[-v-1]for v in c if v<0)for c in C):continue
        checked+=1
        assert domains is not None
        times=sorted(set(t[::2]))
        for i,(a,b) in domains.items():
            if P[i]==0:assert a<=times.index(t[i-1])<=b
print(n,checked,contradict,w)
