from dual902 import *
from heapq import heapify,heappop,heappush
E=Path(__file__).parent

class Pull(Table):
    def __init__(self,index,chunks,prices,origin,w):
        c,e=index.circuits
        z=index.forward
        constant=0
        cost=Counter()
        default=index.donor^set(origin)
        for j,price in enumerate(prices):
            if j in z.signs:
                t=z.signs[j]
                cost[-t if j in default else t]+=price
            elif (j in default)!=(j in z.on):
                constant+=price
        self.work=w
        self.pool={}
        self.values=[[(0,1,1,1,1)]]
        self.keys=[None]
        self.cost=cost
        self.trace={}
        A={0:((),0)}
        for p in c.live:
            w.charge('walk',1)
            op,x,y,f=c.proofs[p]
            _,u,v,g=e.proofs[p]
            a,i=A[x.proof]
            if op=='lit':
                assert f==x.shift and g==u.shift
                A[p]=(a,i+cost[y])
                continue
            b,j=A[y.proof]
            if op=='mul':
                assert f==x.shift+y.shift and g==u.shift+v.shift
                A[p]=(self.bag(a+b),i+j)
            else:
                alpha,beta=x.shift-f,u.shift-g
                gamma,delta=y.shift-f,v.shift-g
                assert min(alpha,beta,gamma,delta)>=0
                wa=self.total(a)+alpha+beta
                wb=self.total(b)+gamma+delta
                W=max(wa,wb)
                l=self.expand(a,W-wa)
                r=self.expand(b,W-wb)
                fee=min(i,j)
                common=Counter(l)&Counter(r)
                shared=tuple(common.elements())
                w.charge('pulled',len(shared))
                left=self.fold((Counter(l)-common).elements()),alpha,i-fee
                right=self.fold((Counter(r)-common).elements()),gamma,j-fee
                size=W-self.total(shared)
                g=self.gate(('plus',size,*sorted([left,right])),size)
                A[p]=self.bag(shared+(g,)),fee
        a,i=A[c.root.proof]
        W=index.distance-self.total(a)-c.root.shift-e.root.shift
        assert W>=0
        self.root=a
        self.answers=A
        self.degree=index.bounds[0]-c.root.shift
        self.output=self.fold(self.expand(a,W+sum(index.bounds)-index.distance))
        self.fee=i+constant
        self.result=None
        if 0<=self.degree<=self.width(self.output):
            row=self.values[self.output][self.degree]
            if row:self.result=row[0]+self.fee,*row[1:]



    def total(self,a):
        return sum(self.width(g) for g in a)
    def bag(self,terms):
        self.work.charge('term_slots',len(terms),2000000)
        return tuple(sorted(terms))
    def expand(self,a,k):
        if k==0:return a
        assert k>0
        return a+(self.gate(('slack',k),k),)
    def fold(self,terms):
        heap=[(self.width(g),g) for g in terms]
        heapify(heap)
        while len(heap)>1:
            _,x=heappop(heap);_,y=heappop(heap)
            g=self.times(x,y)
            heappush(heap,(self.width(g),g))
        return heap[0][1] if heap else 0

if __name__=='__main__':
    key=int(sys.argv[1])
    def read(path):return next(s for s in map(json.loads,(E.parent/path).read_text().splitlines()) if s['key']==key)
    z=read('buffer881/data.log')
    prior=read('dual902/main.log')
    idx,route,K,r=setup(z)
    for tag in ('zero','size','old'):
        gc.collect()
        prices,origin=formula_price(tag,K,idx)
        w=Budget()
        rec=r[tag]=dict(work=w)
        try:
            t=Pull(idx,K,prices,origin,w)
            assert list(t.result)==prior[tag]['answer']
            rec.update(answer=t.result)
            del t
        except OverflowError as exc:
            rec.update(error=str(exc))
            if 'memory' in str(exc):break
    print(json.dumps(r,sort_keys=True))
