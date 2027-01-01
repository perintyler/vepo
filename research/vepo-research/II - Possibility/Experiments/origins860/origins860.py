from response_diagram import Responses,EMPTY,shift
from effect_spectrum import formula,Counter,Budget,Histograms,EffectSpectrum
from nearest_reduce import reduce_formula,elimination_order,Infeasible

def pins(A):return {(i if v else -i,) for i,v in A.items()}

class Sets(Responses):
    def __init__(self,seq,w):
        super().__init__(seq,w)
        self.ids={1:1}
        self.support={1:1}
    def terminal(self,m):
        assert m&1
        if m.bit_length()>8192:raise OverflowError('degrees')
        if m not in self.ids:
            self.work.charge('nodes',1,160000)
            self.ids[m]=len(self.nodes)
            self.support[len(self.nodes)]=m
            self.nodes.append(None)
            self.level.append(len(self.order))
        return self.ids[m],0
    def apply(self,mul,a,b,d=0):
        if d>350:raise OverflowError('set depth')
        self.work.charge('apply',1)
        if not a[0]:return EMPTY if mul else b
        if not b[0]:return EMPTY if mul else a
        if mul:
            base=a[1]+b[1]
            if a[0]==1 or b[0]==1:return max(a[0],b[0]),base
            a,b=(a[0],0),(b[0],0)
        else:
            if a==b:return a
            base=min(a[1],b[1])
            a,b=shift(a,-base),shift(b,-base)
        key=mul,min(a,b),max(a,b)
        if key not in self.memo:
            self.work.charge('memo',1,260000)
            i,f=a;j,g=b
            level=min(self.level[i],self.level[j])
            if level==len(self.order):
                u,v=self.support[i],self.support[j]
                if mul:
                    if u.bit_count()>v.bit_count():u,v=v,u
                    self.work.charge('sumset',u.bit_count())
                    m=0
                    while u:
                        t=u&-u;u-=t
                        m|=v<<(t.bit_length()-1)
                else:m=(u<<f)|(v<<g)
                edge=self.terminal(m)
            else:
                l,h=self.split(i,level)
                p,q=self.split(j,level)
                edge=self.make(level,self.apply(mul,shift(l,f),shift(p,g),d+1),self.apply(mul,shift(h,f),shift(q,g),d+1))
            self.memo[key]=edge
        return shift(self.memo[key],base)

from spectrum_circuit import Circuit,Edge,UNIT

class Packed(Circuit):
    def _record(self,op,a,b,gate,fee):
        return Edge(gate,fee,int(bool(gate)))
    def expand(self,roots,support,v):
        s=v+1
        if s>8192:raise OverflowError('count')
        stack=[a.gate for a in roots.values()]
        live=set()
        while stack:
            p=stack.pop()
            if p and p not in live:
                live.add(p)
                stack.extend(i for i,d in self.gates[p][1:])
        w=self.work
        vals={0:1}
        for k in sorted(live):
            w.charge('live',1)
            mul,(i,x),(j,y)=self.gates[k]
            a,b=vals[i],vals[j]
            if mul:
                assert not (x or y)
                size=a.bit_length()+b.bit_length()
                w.charge('limbs',((a.bit_length()+63)//64)*((b.bit_length()+63)//64))
            else:size=max(a.bit_length()+x*s,b.bit_length()+y*s)+1
            if size>1000000:raise OverflowError('packed length')
            w.charge('storage',size,500000000)
            vals[k]=a*b if mul else (a<<(x*s))+(b<<(y*s))
        out={}
        mask=(1<<s)-1
        for node,edge in roots.items():
            bits=vals[edge.gate]
            d=edge.shift
            while bits:
                w.charge('output',1,2000000)
                n=bits&mask
                if n:
                    m=support[node]<<d
                    assert m not in out and m.bit_length()<=8192
                    out[m]=n
                bits>>=s
                d+=1
        assert sum(out.values())<=1<<v
        return out

class Fibers(Histograms):
    def __init__(self,seq,w):
        super().__init__(seq,Packed(w),w)
        self.dd=Sets(seq,w)
    def add(self,tab,edge,L,R=None):
        n,f=edge
        if not n:return
        self.work.charge('arrivals',1,2000000)
        value=(L if R is None else self.circuit.times(L,R)).moved(f)
        tab[n]=self.circuit.plus(tab[n],value) if n in tab else value
    def join(self,L,R):
        tab={}
        for i,l in L.items():
            self.work.charge('products',len(R),2000000)
            for j,r in R.items():self.add(tab,self.dd.apply(True,(i,0),(j,0)),l,r)
        return tab
    def run(self,seq,rows,V,cost,f):
        for c in sorted(map(sorted,rows)):
            n,p=self.dd.clause(c)
            if not n:raise Infeasible()
            self.put({n:UNIT.moved(p)})
        for t,i in enumerate(seq):
            parts=self.buckets[t] or [{1:UNIT}]
            self.buckets[t]=[]
            while len(parts)>1:
                self.work.charge('sort',len(parts))
                parts.sort(key=len,reverse=True)
                parts.append(self.join(parts.pop(),parts.pop()))
            tab={}
            for n,L in parts[0].items():
                a,b=self.dd.split(n,t)
                a,b=shift(a,cost[-i]),shift(b,cost[i])
                if i in V:
                    self.add(tab,a,L)
                    self.add(tab,b,L)
                else:self.add(tab,self.dd.apply(False,a,b),L)
            self.put(tab,t)
        ans={1:UNIT.moved(f)}
        for p in sorted(self.buckets[-1],key=len):ans=self.join(ans,p)
        return self.circuit.expand(ans,self.dd.support,len(V))

def compute(A,H,K,w):
    if len(A)>=8192:raise OverflowError('width')
    rows,pay,flags=formula(A,pins(A),H,{},K,w)
    assert pay==set(A)
    try:
        rows,_,fixed,rep=reduce_formula(rows,set(A)|set(flags),w)
        V={abs(rep[i]) for i in flags if i in rep}
        cost=Counter(rep[i] for i in pay if i in rep)
        seq=elimination_order(rows,V,rep,w,2)
        return Fibers(seq,w).run(seq,rows,V,cost,len(pay&fixed))
    except Infeasible:return {}
