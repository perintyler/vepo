from condition324 import *
from itertools import product
tree={():900,(900,):1326,(-900,):2109,(900,-1326):1787,(900,-1326,-1787):1884,
      (-900,-2109):2020,(900,1326):1787,(900,-1326,1787):2109}
def leaves(V,C,tree,w):
    used=set()
    def branch(path,R,assigned):
        if path not in tree:
            yield path,assigned,R
            return
        used.add(path)
        v=tree[path]
        assert v>0 and v in support(R)
        for x in (v,-v):
            S,n=restrict(R,[x],w)
            if S is not None:yield from branch(path+(x,),S,assigned+n)
    yield from branch((),C,0)
    assert used==tree.keys()
def dense(C,t,order,w):
    pool=defaultdict(list)
    rank={v:j for j,v in enumerate(order)}
    live=0
    def store(S,table):
        nonlocal live
        assert len(table)==1<<len(S) and list(S)==sorted(S,key=rank.get)
        live+=len(table)
        w['peak']=max(w['peak'],live)
        if live>1000000:raise OverflowError('stored')
        pool[S[0]].append((S,table))
    def clause(seq):
        seq=sorted(seq,key=lambda p:rank[p[0]])
        table=[1]*(1<<len(seq))
        table[sum((not s)<<i for i,(v,s)in enumerate(seq))]=0
        store([v for v,s in seq],table)
    for j,c in enumerate(C,1):
        if len(c)>t:
            store([-j],[1,-1])
            for i in c:clause([(-j,False),(abs(i),i<0)])
        else:clause([(abs(i),i>0)for i in c])
    total=1
    for pos,v in enumerate(order):
        w['step']=pos
        batch=pool.pop(v,[])
        if not batch:
            total*=2;continue
        rest=sorted({i for S,T in batch for i in S[1:]},key=rank.get)
        size=1<<len(rest)
        if size>2**19:raise OverflowError('width')
        w.charge("bag",2*size)
        w.charge("entries",2*size*len(batch))
        updates=[[]for i in rest];tabs=[]
        for j,(S,T)in enumerate(batch):
            assert S[0]==v
            tabs.append(T)
            for b,x in enumerate(S[1:],1):updates[rest.index(x)].append((j,1<<b))
        indices=[0]*len(batch)
        out=[0]*size
        for k in range(size):
            if k:
                for j,bit in updates[(k&-k).bit_length()-1]:indices[j]^=bit
            a=b=1
            for j,tab in enumerate(tabs):
                z=indices[j]
                a*=tab[z];b*=tab[z+1]
            out[k^(k>>1)]=a+b
        bits=max(abs(x).bit_length()for x in out)
        w['bits']=max(w['bits'],bits)
        if bits>8192:raise OverflowError("bits")
        live-=sum(map(len,tabs))
        if rest:store(rest,out)
        else:total*=out[0]
    assert not live and not pool and total>=0
    return total
def main():
    V,C=reduced322()
    w=Work();answer=0;trials=0;total=Counter()
    for path,n,R in leaves(V,C,tree,w):
        U=support(R)
        k=len(V)-n-len(U)
        assert k>=0
        G=graph322(U,R,3)
        order,width=order322(G,True,Work())
        slots=sum(2<<j for j in width)
        trials+=slots
        local=Work()
        print("start",path,len(U),n,k,max(width),slots,flush=True)
        z=None
        try:
            z=dense(R,3,order,local)
            total.update({i:local[i]for i in ('entries','bag')})
            print("dense",z.bit_length(),sha256(str(z).encode()).hexdigest(),local,flush=True)
            assert local["bag"]==slots
        except OverflowError as e:print("dense limit",e,local,flush=True)
        local=Work()
        try:
            y=count323(U,R,3,order,False,local)
            if z is None:z=y
            assert y==z
            print('diagram',local,flush=True)
            total.update({i:local[i]for i in ('apply','nodes')})
        except OverflowError as e:print('diagram limit',e,local,flush=True)
        assert z is not None
        answer+=z<<k
    assert trials==17510094
    print("total",answer,answer.bit_length(),total,w)
if __name__=='__main__':main()
