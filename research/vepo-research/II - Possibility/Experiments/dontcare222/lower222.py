from reduce222 import *

def lower(A,p,L,w):
    rng=Random(22211)
    sig=list(A.sig)
    # Every projected assignment is legitimate for the lower bound. On
    # impossible ones every base is admissible.
    count=4096
    U=(1<<count)-1
    tests=[rng.getrandbits(count)for _ in range(p.n)]
    pools=[]
    for _ in range(count//4):
        if not sig:break
        pools.append(union(rng.sample(sig,rng.randrange(1,min(12,len(sig))+1))))
    for i in range(len(tests)):
        h=count//4
        tests[i]&=~((1<<h)-1)
        tests[i]|=sum(1<<j for j,m in enumerate(pools)if m>>i&1)
    values=[0,U]
    for i,l,r in p.nodes[2:]:
        w.charge("vectors",1)
        values.append((values[l]&~tests[i-1]) | (values[r]&tests[i-1]))
    def incompatible(u,v):
        w.charge("tests",len(L))
        q=U
        for x,y in zip(u,v):
            q&=x|y
            if not q:return False
        return True
    front={tuple(L)}
    sizes=[]
    for i in range(1,p.n+1):
        nxt=set()
        group=[]
        for row in sorted(front):
            if 0 in row:continue
            w.charge('front',1,200000)
            x,y=split(p,row,i)
            nxt.update([x,y])
            if x==y:continue
            vx=tuple(values[j]for j in x)
            vy=tuple(values[j]for j in y)
            if incompatible(vx,vy):group.append(tuple(values[j]for j in row))
        chosen=[]
        for row in sorted(group,key=lambda v:-sum(b.bit_count()for b in v)):
            if all(incompatible(row,z)for z in chosen):chosen.append(row)
        if group:sizes.append((i,len(chosen),len(group)))
        front=nxt
    return sum(k for i,k,m in sizes),sizes

if __name__=='__main__':
    for (t,n,g,R,c),(tag,(J,_))in zip(fixtures(),saved(),strict=True):
        assert t==tag
        A=Model(n,g,R,Work())
        p,L=project(A,J)
        w=Work()
        try:print(t,lower(A,p,L,w),w,flush=True)
        except OverflowError as e:print("stop",t,e,w)
