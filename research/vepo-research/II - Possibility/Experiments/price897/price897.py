from tight896 import *
from route_saturation import SaturatedRoute,minimum_total_bound
from route_suffix import SuffixIndex
from route_components import endpoints
from route_address import pins
from repair_rules import labels,valid
import gc
E=Path(__file__).parent

class Table:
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
        A={0:(0,0)}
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
                A[p]=(self.times(a,b),i+j)
            else:
                alpha,beta=x.shift-f,u.shift-g
                gamma,delta=y.shift-f,v.shift-g
                assert min(alpha,beta,gamma,delta)>=0
                wa=self.width(a)+alpha+beta
                wb=self.width(b)+gamma+delta
                W=max(wa,wb)
                l=self.pad(a,W-wa)
                r=self.pad(b,W-wb)
                fee=min(i,j)
                left,right=(l,alpha,i-fee),(r,gamma,j-fee)
                A[p]=self.gate(('plus',W,*sorted([left,right])),W),fee
                self.trace[p]=(left,right)
        a,i=A[c.root.proof]
        W=index.distance-self.width(a)-c.root.shift-e.root.shift
        assert W>=0
        self.root=a
        self.answers=A
        self.degree=index.bounds[0]-c.root.shift
        self.output=self.pad(a,W+sum(index.bounds)-index.distance)
        self.fee=i+constant
        self.result=None
        if 0<=self.degree<=self.width(self.output):
            row=self.values[self.output][self.degree]
            if row:self.result=row[0]+self.fee,*row[1:]
        assert bool(self.result)==bool(index.n)

    def width(self,i):return len(self.values[i])-1

    def times(self,x,y):
        if not x or not y:return x or y
        return self.gate(('mul',min(x,y),max(x,y)),self.width(x)+self.width(y))

    def pad(self,x,k):
        if k==0:return x
        assert k>0
        return self.times(x,self.gate(('slack',k),k))

    def gate(self,key,W):
        if key in self.pool:return self.pool[key]
        w=self.work
        w.charge('gates',1,160000)
        w.charge('cells',W+1,2000000)
        if W>8192:raise OverflowError('degree')
        op=key[0]
        out=[None]*(W+1)
        if op=='slack':
            for i in range(W+1):out[i]=(0,1,int(i==0),int(i==W),0)
        elif op=='mul':
            X,Y=self.values[key[1]],self.values[key[2]]
            w.charge('pairs',len(X)*len(Y))
            for i,x in enumerate(X):
                if x is None:continue
                p,n,l,h,b=x
                for j,y in enumerate(Y):
                    if y is None:continue
                    q,m,u,v,c=y
                    k=i+j
                    z=out[k]
                    price=p+q
                    if z and price>z[0]:continue
                    count=l*m+(n-l)*v
                    if not count:continue
                    if not z or price<z[0]:
                        out[k]=(price,count,l*u,h*v,b*c)
                    else:
                        out[k]=(price,z[1]+count,z[2]+l*u,z[3]+h*v,z[4]+b*c)
        else:
            for g,start,fee in key[2:]:
                w.charge('sums',len(self.values[g]))
                for i,x in enumerate(self.values[g],start):
                    if x is None:continue
                    z=out[i]
                    price=x[0]+fee
                    if not z or price<z[0]:out[i]=(price,*x[1:])
                    elif price==z[0]:out[i]=(price,*(k+j for k,j in zip(x[1:],z[1:])))
        assert out[0] and out[-1]
        if any(n.bit_length()>8192 for x in out if x for n in x):raise OverflowError('bits')
        self.pool[key]=len(self.values)
        self.values.append(out);self.keys.append(key)
        return len(self.values)-1

def setup(z):
    w=Budget()
    chunks=[(p,tuple(q),n) for p,q,n in z['K']]
    obs={i:q for i,(_,q,_) in enumerate(chunks)}
    patterns=[labels({i:i in ids for i in z['V']},obs) for ids in z['inputs']]
    hard=set(map(tuple,z['F']))
    a,c,cap=endpoints(set(z['V']),hard,obs,*patterns,w)
    d=sum(a[i]!=c[i] for i in a)
    cap=minimum_total_bound(a,c,hard,cap,w)
    route=SaturatedRoute(a,c,hard,cap,w)
    r=dict(key=z['key'],work=w,peak=cap,distance=d,queries=[])
    lo,hi=d//2,(d+1)//2
    index=SuffixIndex(a,c,route.rows,chunks,lo,hi,r)
    return index,route,chunks,r

def formula_price(tag,chunks,index):
    if tag=='zero':return [0]*len(chunks),set()
    if tag=='old':return [n for _,_,n in chunks],index.donor
    assert tag=='size'
    return [n for _,_,n in chunks],set()

def panel(z):
    index,route,chunks,r=setup(z)
    for c in index.circuits:c.values.clear()
    prior=next(t for t in map(json.loads,(E.parent/'native894/sweep.log').read_text().splitlines()) if t['key']==z['key'])
    assert prior['volume']==index.n
    for tag in ['zero','size','old']:
        gc.collect()
        prices,origin=formula_price(tag,chunks,index)
        values=[sum(prices[j] for j in origin^set(s['active'])) for s in prior['queries']]
        w=Budget()
        s=r[tag]=dict(work=w,samples=values)
        try:
            table=Table(index,chunks,prices,origin,w)
            assert table.result[0]<=min(values)
            if tag=='zero':assert table.result[:2]==(0,index.n)
            s.update(answer=table.result)
            del table
        except OverflowError as exc:
            s.update(error=str(exc))
            if 'memory' in str(exc):break
    print(json.dumps(r,sort_keys=True))
if __name__=='__main__':
    panel(next(s for s in map(json.loads,(E.parent/'buffer881/data.log').read_text().splitlines()) if s['key']==int(sys.argv[1])))
