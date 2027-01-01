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

class Fibers(Histograms):
    def __init__(self,seq,w):
        super().__init__(seq,None,w)
        self.dd=Sets(seq,w)
    def add(self,tab,edge,L,R=None):
        n,f=edge
        if not n:return
        self.work.charge('arrivals',1,2000000)
        if R is None:R={0:1}
        self.work.charge('writes',len(L)*len(R),2000000)
        row=tab.setdefault(n,Counter())
        for i,x in L.items():
            for j,y in R.items():
                v=row[i+j+f]+x*y
                if v.bit_length()>8192:raise OverflowError('count')
                row[i+j+f]=v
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
            self.put({n:{p:1}})
        for t,i in enumerate(seq):
            parts=self.buckets[t] or [{1:{0:1}}]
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
        ans={1:{f:1}}
        for p in sorted(self.buckets[-1],key=lambda a:sum(map(len,a.values()))):ans=self.join(ans,p)
        out={}
        for n,row in ans.items():
            for k,v in row.items():
                mask=self.dd.support[n]<<k
                assert mask not in out
                out[mask]=v
        return out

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
