from choose898 import *
from route_address import interval_order
from route_masks import Masks, indices
from route_components import closure
from route_suffix import structure
from spectrum_circuit import UNIT,Edge
from effect_spectrum import EffectSpectrum,formula
from typing import NamedTuple
from types import SimpleNamespace
from migration_check import require
E=Path(__file__).parent

class Twin(NamedTuple):
    first:Edge
    last:Edge
    def moved(self,fees):
        return Twin(*(e.moved(p) for e,p in zip(self,fees)))

class DualMasks(Masks):
    def visit(self,V,R,d):
        if not V:
            require(not R)
            return Twin(UNIT,UNIT)
        return super().visit(V,R,d)
    def build_masks(self,V,R,d,parts):
        if len(parts)>1 or V&self.show:
            return super().build_masks(V,R,d,parts)
        j=max(indices(V),key=lambda i:self.degree(i,R))
        v=self.ids[j]
        a,b=[self.descend(V,R,t,d) for t in (-v,v)]
        if a is None or b is None:return a or b
        require(all(e.proof==0 for e in a+b))
        return Twin(*(UNIT.moved(min(x.shift,y.shift)) for x,y in zip(a,b)))

class TwinCircuit:
    def __init__(self,work):
        self.work=work
        self.both=[SimpleNamespace(proofs=[None]) for _ in range(2)]
    def add(self,op,a,b,fees):
        self.work.charge('proof',1,200000)
        p=len(self.both[0].proofs)
        for c,x,y,fee in zip(self.both,a,b,fees):
            require(len(c.proofs)==p and fee<=8192)
            c.proofs.append((op,x,y,fee))
        return Twin(*(Edge(0,fee,p) for fee in fees))
    def label(self,a,t):
        return self.add('lit',a,(t,t),[x.shift for x in a])
    def times(self,a,b):
        if not a.first.proof:return b.moved([x.shift for x in a])
        if not b.first.proof:return a.moved([y.shift for y in b])
        return self.add('mul',a,b,[x.shift+y.shift for x,y in zip(a,b)])
    def plus(self,a,b):
        return self.add('add',a,b,[min(x.shift,y.shift) for x,y in zip(a,b)])
    def finalize(self,edge):
        seen=set()
        stack=[edge.first.proof]
        while stack:
            p=stack.pop()
            if p and p not in seen:
                seen.add(p)
                x=structure(self.both[0],p)
                assert x==structure(self.both[1],p)
                stack.append(x[1])
                if x[0]!='lit':stack.append(x[2])
        live=sorted(seen)
        for c,e in zip(self.both,edge):
            c.live=live
            c.root=e
        return self.both

class Dual:
    accept=SuffixIndex.accept
    def __init__(self,start,end,rows,chunks,low,high,out):
        require(pins(start)&pins(end)<=rows)
        self.distance=sum(start[i]!=end[i] for i in start)
        require(0<=low<=high<=self.distance)
        self.bounds=high,self.distance-low
        self.donor=labels(start,{j:q for j,(_,q,_) in enumerate(chunks)})
        self.order,self.rep=interval_order(start,rows,chunks,out.setdefault('certificate',Budget()))
        w=out.setdefault('dual',Budget())
        raw,pay,flags=formula(start,pins(start),rows,{},chunks,w)
        assert pay==set(start)
        simple,V,fixed,rep=closure(raw,pay|set(flags),w)
        z=self.forward=EffectSpectrum.__new__(EffectSpectrum)
        z.signs={j:rep[i] for i,j in flags.items() if i in rep}
        z.visible=set(map(abs,z.signs.values()))
        z.on={j for i,j in flags.items() if i in fixed}
        costs=defaultdict(lambda:[0,0])
        constant=[0,0]
        for i in pay:
            for j,s in enumerate((1,1 if start[i]==end[i] else -1)):
                if i in rep:costs[s*rep[i]][j]+=1
                else:
                    require(i in fixed or -i in fixed)
                    constant[j]+=int(s*i in fixed)
        circuit=TwinCircuit(w)
        compiler=DualMasks(circuit,z.visible,costs)
        root=compiler.solve(V,frozenset(tuple(sorted(c)) for c in simple))
        require(root is not None)
        self.circuits=circuit.finalize(root.moved(constant))
        w['liveproof']=len(self.circuits[0].live)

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
    index=Dual(a,c,route.rows,chunks,lo,hi,r)
    return index,route,chunks,r


if __name__=='__main__':
    key=int(sys.argv[1])
    def read(path):return next(s for s in map(json.loads,(E.parent/path).read_text().splitlines()) if s['key']==key)
    z=read('buffer881/data.log')
    prior=read('choose898/main.log')
    idx,route,K,r=setup(z)
    for k in ('proof','memo','liveproof','residual','primal'):
        assert r['dual'][k]==prior['left'][k]==prior['right'][k]
    for tag in ('zero','size','old'):
        gc.collect()
        prices,origin=formula_price(tag,K,idx)
        w=Budget()
        t=Table(idx,K,prices,origin,w)
        assert list(t.result)==prior[tag]['answer']
        assert w==prior[tag]['work']
        rec=r[tag]=dict(work=w,answer=t.result,samples=[])
        for old in prior[tag]['samples']:
            s={}
            choose(idx,t,old['rank'],s)
            for k in ('active','lo','hi','rank'):assert s[k]==old[k]
            rec['samples'].append(s)
        del t
    print(json.dumps(r,sort_keys=True))
