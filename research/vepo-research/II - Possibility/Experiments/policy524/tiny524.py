from policy524 import *
from posterior518 import Work,subsets
from itertools import product
from random import Random
rng=Random(524)
w=Work()
forest=Forest(w)
W=list(map(bytes,product(b'ab',repeat=3)))
n=0
for _ in range(150):
    K=set(rng.sample(W,rng.randint(1,7)))
    v={x:{0:1,1:rng.randint(-1,1),2:rng.randint(0,2)} for x in rng.sample(W,rng.randint(0,8))}
    m,=models([],K,v,w)
    f,R=policies(m,m.table.fixed,v,[(0,3)],forest,w)
    for root in R.values():
        for s in map(bytes,product(b'ab\x00\xff',repeat=3)):
            yes,count=forest.lookup(root,s)
            assert yes==(s in K) and int(yes)*3<=count<=3
            n+=1
    def brute(q,k,J):
        if not k or not J:return 0
        return sum(q.values())+min(sum(brute({s:y for s,y in q.items() if s[j]==x},[s for s in k if s[j]==x],J-{j}) for x in b'ab') for j in J)
    for u in subsets(3):
        q={x:sum(a for b,a in z.items() if not b or b&u) for x,z in v.items()}
        assert brute(q,K,{0,1,2})==min(sum(a for b,a in zip(f.cols,row) if not b or b&u) for row in R)
    block=[(rng.randrange(4),x,16) for x in range(16)]
    roots,nodes=dispatch({3:block},w)
    for c,x,_ in block:
        for y in [x,x+16]:
            i=roots[3]
            while i>=0:
                j,l,h=nodes[i]
                i=h if y>>j&1 else l
            assert c==~i
print(n,dict(w))
