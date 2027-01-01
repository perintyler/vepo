from ordinal328 import *
rng=Random(328);cnt=0;w=Work()
for j in range(150):
    V=set(range(1,4+j%6));C=[]
    for _ in range(j%10):
        c=rng.sample(sorted(V),rng.randint(1,3))
        C.append(tuple(sorted(i*rng.choice([1,-1])for i in c)))
    L=rng.sample(sorted(V),len(V))
    index=direct(V,C,L,Work())
    good=[]
    for x in product((False,True),repeat=len(V)):
        M=dict(zip(reversed(L),x))
        if all(any(M[abs(i)]==(i>0)for i in c)for c in C):good.append(M)
    assert index[0]==len(good)
    for k,M in enumerate(good):
        assert address(index,k,w)==M and address(index,None,w,M)==k
        cnt+=1
print("cases",150,cnt,w)
