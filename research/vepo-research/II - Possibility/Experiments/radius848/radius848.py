from repair_rules import valid,labels,holds,TRUE
from effect_spectrum import Budget,Histograms,Counter
from nearest_reduce import Infeasible,reduce_formula,elimination_order

def physical(x,y,B,F,K,shared,w):
    assert x.keys()==y.keys()
    n=0
    cnf=set()
    def fresh():
        nonlocal n
        n+=1
        if n>=8192:raise OverflowError('mask')
        return n
    def add(*c):
        w.charge('raw',1+len(c),2000000)
        if TRUE not in c and not any(-t in c for t in c):cnf.add(frozenset(c)-{-TRUE})
    def wire(rows):
        v={i:fresh() for i in sorted(x)}
        for c in rows:add(*(at(v,t) for t in c))
        return v
    def at(v,t):
        if abs(t)==TRUE:return t
        return v[abs(t)] if t>0 else -v[-t]
    A,D,L=wire(B),wire(B),wire(F)
    R=L if shared else wire(F)
    for q in sorted(set(tuple(q) for _,q,v in K)):
        for a,s in [(A,x),(D,y)]:
            if all(holds(s,t) for t in q):
                for t in q:add(at(a,t))
            else:add(*(-at(a,t) for t in q))
        if not shared:
            u=fresh()
            for final in [L,R]:
                terms=[at(final,t) for t in q]
                for t in terms:add(-u,t)
                add(u,*(-t for t in terms))
    def fee(a,b):
        costs=set()
        for i in sorted(x):
            h=fresh()
            costs.add(h)
            add(-a[i],b[i],h)
            add(a[i],-b[i],h)
        return costs
    pay=fee(A,L),fee(D,R)
    return cnf,pay,(A,D,L,R),n

def prune(row,w):
    w.charge('scan_keys',len(row)*len(row).bit_length())
    b=10**8
    out=[]
    for k in sorted(row):
        v,m=row[k]
        if v<b:
            b=v
            out.append((k,v,m))
    w.charge('retain',len(out),2000000)
    w.charge('live',1)
    return out

def insert(row,a,b,m):
    if a not in row or b<row[a][0]:row[a]=(b,m)

class System(Histograms):
    def merge(self,tab,L,R,n):
        if not n:return
        out=tab.setdefault(n,{})
        self.work.charge('pairs',len(L)*len(R))
        for i,j,m in L:
            for u,v,s in R:insert(out,i+u,j+v,m|s)
    def join(self,x,y):
        table={}
        for i,L in x.items():
            self.work.charge("products",len(y),2000000)
            for j,R in y.items():
                n,f=self.dd.minimum([([(i,0),(j,0)],0)])
                assert not f
                self.merge(table,L,R,n)
        return {k:prune(v,self.work) for k,v in table.items()}
    def front(self,seq,rows,cost,base):
        unit=[(0,0,0)]
        for c in sorted(map(sorted,rows)):
            n,f=self.dd.clause(c)
            if not n:raise Infeasible('empty')
            self.put({n:unit})
        for t,i in enumerate(seq):
            parts=self.buckets[t]
            self.buckets[t]=[]
            if not parts:parts=[{1:unit}]
            while len(parts)>1:
                self.work.charge('sort',len(parts))
                parts.sort(key=len,reverse=True)
                parts.append(self.join(parts.pop(),parts.pop()))
            table={}
            for node,L in parts[0].items():
                for s,(k,f) in zip((-i,i),self.dd.split(node,t)):
                    assert not f
                    self.merge(table,L,[(cost[0][s],cost[1][s],1<<i if s>0 else 0)],k)
            self.put({k:prune(v,self.work) for k,v in table.items()},t)
        ans={1:[(*base,0)]}
        for tab in sorted(self.buckets[-1],key=lambda x:len(x[1])):ans=self.join(ans,tab)
        return ans[1]

def solve(x,y,B,F,K,shared,w):
    cnf,pay,wires,n=physical(x,y,B,F,K,shared,w)
    try:
        rows,V,fixed,rep=reduce_formula(cnf,set(range(1,n+1)),w)
        seq=elimination_order(rows,V,rep,w,0)
        cost=[Counter(rep[t] for t in p if t in rep) for p in pay]
        base=[len(p&fixed) for p in pay]
        front=System(seq,None,w).front(seq,rows,cost,base)
    except Infeasible:return None
    a,b,m=min(front,key=lambda t:(max(t[:2]),sum(t[:2]),t[0]))
    def value(t):
        if t in rep:return bool(m>>abs(rep[t])&1)==(rep[t]>0)
        return t in fixed
    assert valid({i:value(i) for i in range(1,n+1)},cnf)
    A,D,L,R=[{i:value(v) for i,v in wire.items()} for wire in wires]
    obs={j:q for j,(_,q,c) in enumerate(K)}
    def dist(p,q):return sum(p[i]!=q[i] for i in p)
    assert valid(A,B) and valid(D,B) and valid(L,F) and valid(R,F)
    assert labels(A,obs)==labels(x,obs) and labels(D,obs)==labels(y,obs)
    assert labels(L,obs)==labels(R,obs) and (not shared or L==R)
    assert (a,b)==(dist(A,L),dist(D,R))
    return dict(radius=max(a,b),pair=[a,b],front=[(a,b) for a,b,_ in front],delta=dist(L,R),
                bits=[[i for i in sorted(v) if v[i]] for v in (A,D,L,R)],active=sorted(labels(L,obs)))
