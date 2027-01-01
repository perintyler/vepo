from spectrum_circuit import Circuit,Edge,UNIT
from fibers859 import formula,pins,EffectSpectrum,Budget
from interval862 import certify
from closure855 import closure
from repair_rules import labels,valid,toggle
from effect_prices import witness
from collections import defaultdict
from heapq import heapify,heappop,heappush

class Prefix:
    def __init__(self,A,H,K,cap,w):
        self.z=z=EffectSpectrum(A,pins(A),H,{},K)
        self.w=w
        self.donor=labels(A,{j:q for j,(_,q,v) in enumerate(K)})
        self.c=z.circuit
        self.root=self.c.root
        self.cap=cap
        self.index=Circuit(w)
        self.index.values={0:[1]}
        self.value={0:UNIT}
        self.users=defaultdict(set)
        self.hook=defaultdict(list)
        self.fixed=set()
        for p in self.c.live:
            op,a,b,f=self.c.proofs[p]
            self.users[a.proof].add(p)
            if op=='lit':
                self.hook[b].append(p)
                self.value[p]=self.value[a.proof]
            else:
                self.users[b.proof].add(p)
                self.value[p]=self.eval(p)
        self.cache=self.count()
        assert self.cache==(sum(z.counts.values()),sum(n for k,n in z.counts.items() if k<=cap))
    def eval(self,p):
        op,a,b,base=self.c.proofs[p]
        x=self.value[a.proof]
        if op=='lit':return None if -b in self.fixed else x
        y=self.value[b.proof]
        if op=='mul':
            if x is None or y is None:return
            gate=x.gate or y.gate
            if x.gate and y.gate:gate=self.index._gate(True,(x.gate,0),(y.gate,0))
            return Edge(gate,x.shift+y.shift,0)
        if x is not None:x=x.moved(a.shift-base)
        if y is not None:y=y.moved(b.shift-base)
        if x is None or y is None:return x or y
        fee=min(x.shift,y.shift)
        gate=self.index._gate(False,(x.gate,x.shift-fee),(y.gate,y.shift-fee))
        return Edge(gate,fee,0)
    def count(self):
        e=self.value[self.root.proof]
        if e is None:return 0,0
        index=self.index
        needed=set();stack=[e.gate]
        while stack:
            i=stack.pop()
            if i not in index.values and i not in needed:
                needed.add(i)
                stack.extend(p for p,d in index.gates[i][1:])
        for i in sorted(needed):
            self.w.charge('live',1)
            index.values[i]=index._evaluate(i)
        row=index.values[e.gate]
        bound=max(0,self.cap-self.root.shift-e.shift+1)
        self.w.charge('slice',len(row))
        return sum(row),sum(row[:bound])
    def trial(self,j,active):
        delta=active!=(j in self.donor)
        if j not in self.z.signs:
            return (self.cache if delta==(j in self.z.on) else (0,0)),None
        t=self.z.signs[j]*(1 if delta else -1)
        if t in self.fixed:return self.cache,None
        if -t in self.fixed:return (0,0),None
        self.fixed.add(t)
        todo=list(self.hook[-t])
        seen=set(todo)
        heapify(todo)
        undo=[]
        while todo:
            p=heappop(todo)
            self.w.charge('updates',1)
            x=self.eval(p)
            if x==self.value[p]:continue
            undo.append((p,self.value[p]))
            self.value[p]=x
            for q in self.users[p]:
                if q not in seen:seen.add(q);heappush(todo,q)
        prior=self.cache
        self.cache=self.count()
        return self.cache,(t,prior,undo)
    def undo(self,change):
        if change is not None:
            t,self.cache,values=change
            self.fixed.remove(t)
            self.value.update(values)
    def distance(self,active):
        return self.z.address(active^self.donor,self.w)[0]

def lift(A,H,K,w):
    rows,pay,flags=formula(A,pins(A),H,{},K,w)
    rows,V,fixed,rep=closure(rows,pay|set(flags),w)
    h=V-{abs(rep[i]) for i in flags if i in rep}
    costs=defaultdict(int)
    for i in pay:
        if i in rep:costs[abs(rep[i])]+=1 if rep[i]>0 else -1
    order=certify(rows,h,{i:costs[i] for i in h},w)
    if order is None:raise OverflowError('interval not certified')
    return order,rep

def at(A,C,H,K,L,U,rank,out):
    d=sum(A[i]!=C[i] for i in A)
    assert 0<=L<=U<=d
    H=set(H)
    assert all((i if v else -i,) in H for i,v in A.items() if C[i]==v)
    order,rep=lift(A,H,K,out.setdefault('proof',Budget()))
    left=Prefix(A,H,K,U,out.setdefault('lw',Budget()))
    right=Prefix(C,H,K,d-L,out.setdefault('rw',Budget()))
    out.update(left=left.z.work,right=right.z.work)
    def size(a,b):
        assert a[0]==b[0]
        n=a[1]+b[1]-a[0]
        assert 0<=n<=a[0]
        return n
    n=out['volume']=size(left.cache,right.cache)
    if not n:return None
    assert 0<=rank<n
    active=set()
    for j in range(len(K)):
        a,x=left.trial(j,False)
        b,y=right.trial(j,False)
        low=size(a,b)
        assert low<=n
        if rank<low:n=low
        else:
            rank-=low;n-=low
            active.add(j)
            left.undo(x);right.undo(y)
            a,_=left.trial(j,True)
            b,_=right.trial(j,True)
            assert size(a,b)==n
    assert rank==0 and n==1
    lo,hi=left.distance(active),d-right.distance(active)
    out.update(active=sorted(active),lo=lo,hi=hi)
    target=max(L,lo)
    assert target<=min(U,hi)
    obs={j:q for j,(_,q,c) in enumerate(K)}
    def physical(s,v):
        _,start,end,work=witness(s,pins(s),H,{},K,labels(s,obs)^active,v)
        assert start==s and valid(end,H) and labels(end,obs)==active
        return end,work
    a,out['minwork']=physical(A,lo)
    b,out['maxwork']=physical(C,d-hi)
    g=defaultdict(set)
    for i in A:
        if a[i]!=b[i]:
            g[rep[i] if b[i]!=A[i] else -rep[i]].add(i)
    assert set(g)<=set(order)
    def dist(s):return sum(A[i]!=s[i] for i in A)
    out['target']=target
    for t in order:
        if dist(a)==target:break
        if t in g:
            a=toggle(a,g[t])
            assert valid(a,H) and labels(a,obs)==active
    assert dist(a)==target
    return a
