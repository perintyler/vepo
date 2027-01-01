from strict299 import *
rng=Random(299)
w=Work()
P={1:0,2:1,3:0,4:2,5:0}
assert strict(P,[(-i,i+1)for i in range(1,5)],1,1,w)[0]is None
n=checked=contradict=0
for j in range(60):
    k=1+j%2
    C=set()
    for _ in range(5):
        x,y,z=rng.sample(list(P),3)
        C.add(tuple(sorted(rng.choice([(-x,y),(-x,-z,y),(-x,y,z)]))))
    fixed,why=strict(P,sorted(C),1,k,w)
    contradict+=int(fixed is None)
    for t in product(range(5),repeat=5):
        n+=1
        if len(set(t[::2]))>2:continue
        if max(len({P[i+1]for i,a in enumerate(t)if a==b})for b in t)>k:continue
        if any(min(t[v-1]for v in c if v>0)>max(t[-v-1]for v in c if v<0)for c in C):continue
        checked+=1
        assert fixed is not None
        if fixed:
            a,b=sorted(set(t[::2]))
            assert all(t[i-1]==(a if use==-1 else b)for i,use in fixed.items())
print(n,checked,contradict,w)
