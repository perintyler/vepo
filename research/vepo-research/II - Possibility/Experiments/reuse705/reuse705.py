from solver705 import Solver
from dag705 import reduce
from a705 import Archive
from compile704 import price
from learn702 import *
class Index:
    def __init__(self,x,B,F,D,K):
        a=Archive(x,B,F,D,K,set(),{p for p,q,n in K})
        self.data=[(c,sum(1<<i for i in d)) for c,d in a.effects()]
        self.setup=a.work
        self.cache={}
        live=common=0
        if self.data:common=self.data[0][0][3]
        for c,d in self.data:
            live|=c[3]
            common&=c[3]
        self.live,self.common=live,common
    def query(self,x,w):
        k=x&self.live&~self.common
        w.charge('probe',1)
        if k not in self.cache:
            w.charge('entries',1,2000000)
            value=reduce({(price(c,k|self.common),d) for c,d in self.data},w)
            w.charge('items',len(value),2000000)
            self.cache[k]=value
        inc=(self.common&~x).bit_count()
        v=self.cache[k]
        w.charge('emit',len(v))
        if inc:return {((p+inc,b,f),d) for (p,b,f),d in v}
        return v
def support(ix):
    diff=ix.live&~ix.common
    if diff.bit_count()>16:return None
    ids=[1<<i for i in range(diff.bit_length()) if diff>>i&1]
    w=Work()
    values=[]
    for m in range(1<<len(ids)):
        mask=sum(v for i,v in enumerate(ids) if m>>i&1)
        costs=reduce({(price(c,mask),d) for c,d in ix.data},w)
        values.append(frozenset(d for c,d in costs))
    useful=sum(any(v!=values[m^(1<<i)] for m,v in enumerate(values)) for i in range(len(ids)))
    return [useful,len(set(values)),sorted(Counter(values).values()),dict(w)]

def trial(args):
    x,B,F,D,K=args
    n=len({p for p,q,z in K})
    dag=Solver(*args)
    ix=Index(*args)
    rng=Random(705)
    prev=rng.getrandbits(n)
    runs=[]
    for mode in range(2):
        a,b=Work(),Work()
        for i in range(64):
            if mode==0:prev=rng.getrandbits(n)
            else:prev^=1<<rng.randrange(n)
            u=dag.root.get(prev,a)
            v=ix.query(prev,b)
            assert u==v
        runs.append([dict(a),dict(b)])
    def size(t):return [t.live.bit_count(),(t.live&~t.common).bit_count()]
    return [n,size(dag.root),size(ix),support(ix),dict(dag.work),dict(ix.setup),runs]
if __name__=='__main__':
    ks=groups()
    for p,j,V,B,T,D,x,r in samples():
        print('case',json.dumps([p,j,*trial((x,B,B|T,D,ks[p]))]))
