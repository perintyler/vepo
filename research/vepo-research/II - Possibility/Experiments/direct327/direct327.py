from contract325 import *
def direct(V,C,order,w):
    rank={i:k for k,i in enumerate(order)}
    assert len(rank)==len(order)==len(V) and set(rank)==V
    f=ADD(w)
    pool=defaultdict(list)
    for c in C:
        z=ZERO
        for x in sorted(c,key=lambda i:-rank[abs(i)]):
            v=rank[abs(x)]
            z=f.mk(v,z,ONE)if x>0 else f.mk(v,ONE,z)
        scope=frozenset(abs(i)for i in c)
        pool[min(scope,key=rank.get)].append((scope,z))
    total=1
    nextgc=65000
    for j,v in enumerate(order):
        w['step']=j
        batch=pool.pop(v,[])
        value=ONE;scope=set()
        for s,z in sorted(batch,key=lambda p:len(p[0])):
            value=f.apply(True,value,z)
            scope.update(s)
        pool[None].append((v,value))
        scope.discard(v)
        value=f.remove(value,j)
        if scope:pool[min(scope,key=rank.get)].append((frozenset(scope),value))
        else:
            assert value[1]==0
            total*=value[0]
        if len(f.nodes)>nextgc or len(f.memo)>120000:
            f.collect(pool)
            nextgc=min(199000,len(f.nodes)+65000)
    f.collect(pool)
    w['index']=len(f.nodes)
    archive=pool.pop(None,[])
    assert not pool and total>=0
    return total,archive,f
def direct327():
    V,C=reduced322()
    a=0;w=Work();ok=True
    for path,n,R in leaves(V,C,tree,w):
        U=support(R);k=len(V)-n-len(U)
        so,_=order322(graph322(U,R,3),True,Work())
        z=count323(U,R,3,so,False,Work())
        a+=z<<k
        order,width=order322(graph322(U,R,10**6),True,Work())
        print('leaf',path,max(width),sum(2<<j for j in width),z.bit_length(),sha256(str(z).encode()).hexdigest(),flush=True)
        for label,L in [('direct',order),('signed-order',[i for i in so if i>0])]:
            local=Work()
            try:y=direct(U,R,L,local)[0]
            except OverflowError as e:
                print("cap",label,e,local,flush=True);continue
            assert y==z
            print("verified",label,local,flush=True)
            break
        else:ok=False
    expected=int((Path(__file__).parent.parent/'contract325'/'continued.log').read_text().split('total ')[-1].split()[0])
    assert a==expected
    print("totals",ok,sha256(str(a).encode()).hexdigest())
if __name__=='__main__':direct327()
