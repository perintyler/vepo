from sparse import *

def dense(U,old,new,core,w):
    pairs=Counter(zip(old,new))
    w['roots']+=len(old)
    C=U
    while C:
        planes=[0]*(len(old).bit_length()+2)
        def add(mask,weight):
            if not mask:return
            if weight<0:
                mask=C^mask
                bias[0]+=weight
                weight=-weight
            for q in bits(weight):
                row=mask
                i=q.bit_length()-1
                while row:
                    row,planes[i]=row&planes[i],row^planes[i]
                    i+=1
                    w['half_add']+=1
                    assert w['half_add']<=10000000
        w['visits']+=len(pairs)
        bias=[0]
        for (a,n),v in pairs.items():
            live=a&C
            if core:
                if live:add(C&n&~(live if not live&(live-1) else 0),v)
            else:
                if not n&~C:add(n,v)
                if live and not live&(live-1):add(live,-v)
        allowed=C
        score=bias[0]
        for j,p in reversed(list(enumerate(planes))):
            w['extract']+=1
            if allowed&~p:allowed&=~p
            else:score+=1<<j
        b=allowed&-allowed
        yield C,score,b
        C^=b

def test(f,tiny):
    w=Counter()
    z=Counter()
    for core in (False,True):
        direct=list(dense(f.U,f.a,f.b,core,w))
        assert direct==list(sequence(f.U,f.a,f.b,core,z))
        if tiny:
            s=Scheduler(list(range(f.n)),f.a,f.b,Budget())
            for C,v,b in direct:
                assert (v,b)==min((s.forced(C,j) if core else f.cost(C^j)-f.cost(C),j) for j in bits(C))
    return dict(w),dict(z)
if __name__=='__main__':
    rng=Random(12001)
    for n in range(1,14):
        for _ in range(12):
            m=[rng.randrange(1<<n) for i in range(8)]
            g=[]
            for v in m:
                guards=[0]+[i*s for i in labels(v) for s in [-1,1]]
                g.append([(rng.randrange(8),rng.choice(guards)) for _ in range(3)])
            test(Family(fixture=(g,m,n)),True)
    for m in [[1<<i for i in range(64)],[(1<<64)-1]*64,[(1<<64)-1-(1<<i) for i in range(64)]]:
        print('control',test(Family(fixture=([[]]*len(m),m,64)),False))
    for tag in tags+list(history):
        f=Family(tag) if tag in tags else Family(fixture=loadgraph(tag))
        print(tag,test(f,False))
