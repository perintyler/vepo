from strong213 import *
import count213
def pair():
    R=[(1,0,1,2,1),(0,1,1,1,0),(2,0,1,8,4),(0,2,1,4,0)]
    w=Work()
    O,E=vertices(R,w)
    f=cover(O,E,w)
    for fn in (count213.moments,moments):
        print("opposing forced sides",fn.__module__,fn(2,O,E,w,f)[:3],"truth",0,2,2)
pair()
rng=Random(213)
cnt=0
for t in range(95):
    k=rng.randrange(1,8)
    n=rng.randrange(1,8)
    g=Groups(list(range(k)),[(-i,j)for i in range(1,k+1)for j in range(1,i) if not rng.randrange(3)])
    R=[(rng.getrandbits(n),rng.getrandbits(n),rng.randrange(5),b,g.pred[b])for b in g.pred]
    legal=[x for x in range(1<<k) if all(not g.pred[b]&~x for b in bits(x))]
    w=Work()
    O,E=vertices(R,w)
    f=cover(O,E,w)
    Y=set()
    for m in range(1<<n):
        base=sum(c for a,b,c,*_ in R if m&a and m&b)
        v=min(sum(c for a,b,c,y,_ in R if m&(b if x&y else a))for x in legal)
        assert v-base==f(activated(O,m))
        if v>base:Y.add(m)
        cnt+=1
    minimal=[m for m in Y if not any(z&m==z and z!=m for z in Y)]
    assert all(m.bit_count()<=2 for m in minimal)
    assert witnesses(n,O,E,w)==tuple(sum(m.bit_count()==k for m in minimal)for k in [1,2])
print(cnt)
