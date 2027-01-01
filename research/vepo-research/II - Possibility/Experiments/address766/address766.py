from delay761 import *
from collections import Counter

class Spectrum(Fuse):
    def __init__(self,seq):
        super().__init__(seq)
        self.gates=[None]
        self.pool={}
    def gate(self,product,a,b):
        if a>b:a,b=b,a
        key=product,a,b
        if key not in self.pool:
            if len(self.gates)%1024==0:memory()
            self.w.charge("gates",1,160000)
            self.pool[key]=len(self.gates)
            self.gates.append(key)
        return self.pool[key]
    def times(self,a,b):
        i,u=a
        j,v=b
        if u+v>8192:raise OverflowError("degree")
        return (self.gate(True,(i,0),(j,0)) if i and j else i or j),u+v
    def plus(self,a,b):
        i,u=a
        j,v=b
        m=min(u,v)
        return self.gate(False,(i,u-m),(j,v-m)),m
    def eval(self,root):
        r,d=root
        live={0}
        stack=[r]
        while stack:
            i=stack.pop()
            if i in live:continue
            live.add(i)
            for n,f in self.gates[i][1:]:stack.append(n)
        values={0:[1]}
        def allocate(k):
            if k>8193:raise OverflowError("degree")
            self.w.charge("coefficients",k,2000000)
            return [0]*k
        for i in sorted(live-{0}):
            self.w.charge("live",1)
            if not self.w["live"]%128:memory()
            p,(l,u),(h,v)=self.gates[i]
            x,y=values[l],values[h]
            if p:
                assert u==v==0
                self.w.charge("pairs",len(x)*len(y))
                a=allocate(len(x)+len(y)-1)
                for k,t in enumerate(x):
                    if t:
                        for j,s in enumerate(y):a[k+j]+=s*t
            else:
                self.w.charge("sums",len(x)+len(y))
                a=allocate(max(u+len(x),v+len(y)))
                for k,t in enumerate(x):a[k+u]=t
                for k,t in enumerate(y):a[k+v]+=t
            if max(a).bit_length()>8192:raise OverflowError("bits")
            assert a[0] and a[-1]
            values[i]=a
        if d+len(values[r])-1>8192:raise OverflowError("degree")
        self.values=values
        return {d+j:t for j,t in enumerate(values[r]) if t}

class Index(Spectrum):
    def __init__(self,seq):
        super().__init__(seq)
        self.proofs=[None]
    def record(self,op,a,b,x):
        if len(self.proofs)%1024==0:memory()
        self.w.charge("proof",1,200000)
        self.proofs.append((op,a,b,x[1]))
        return x[0],x[1],len(self.proofs)-1
    def label(self,v,sign):
        return self.record("lit",v,sign,v[:2])
    def times(self,a,b):
        x=super().times(a[:2],b[:2])
        if not a[2] or not b[2]:return x[0],x[1],a[2] or b[2]
        return self.record("mul",a,b,x)
    def plus(self,a,b):
        return self.record("add",a,b,super().plus(a[:2],b[:2]))
    def prune(self):
        seen=set()
        stack=[self.root[2]]
        while stack:
            p=stack.pop()
            if not p or p in seen:continue
            seen.add(p)
            op,a,b,_=self.proofs[p]
            stack.append(a[2])
            if op!="lit":stack.append(b[2])
        self.live=sorted(seen)
        self.w['liveproof']=len(seen)
    def weight(self,e,d):
        v=self.values[e[0]]
        k=d-e[1]
        return v[k] if 0<=k<len(v) else 0
    def blocks(self,a,b,total):
        start=max(a[1],total-b[1]-len(self.values[b[0]])+1)
        stop=min(a[1]+len(self.values[a[0]]),total-b[1]+1)
        for d in range(start,stop):
            self.w.charge("block",1)
            u=self.weight(a,d)
            v=self.weight(b,total-d)
            if u*v:yield d,u*v,v

    def select(self,fee,r):
        if type(fee)!=int or type(r)!=int or not 0<=r<self.counts.get(fee,0):raise ValueError("rank")
        stack=[(self.root,fee,r)]
        fixed=set()
        while stack:
            self.w.charge("select",1)
            edge,d,k=stack.pop()
            assert 0<=k<self.weight(edge,d)
            if not edge[2]:continue
            op,a,b,base=self.proofs[edge[2]]
            t=d-edge[1]+base
            if op=="lit":
                assert b not in fixed and -b not in fixed
                fixed.add(b)
                stack.append((a,t,k))
            elif op=="add":
                bound=self.weight(a,t)
                stack.append((a,t,k) if k<bound else (b,t,k-bound))
            else:
                for x,size,v in self.blocks(a,b,t):
                    if k<size:
                        stack.extend(((a,x,k//v),(b,t-x,k%v)))
                        break
                    k-=size
                else:raise AssertionError("product")
        m=self.model
        assert set(map(abs,fixed))==m.visible
        return frozenset(m.on|{j for j,v in m.channels.items() if v in fixed})

    def address(self,output):
        m=self.model
        fixed={v if j in output else -v for j,v in m.channels.items()}
        if len(fixed)!=len(m.visible) or output!=(m.on|{j for j,v in m.channels.items() if v in fixed}):
            raise ValueError("output")
        found={0:(0,0)}
        def lookup(e):
            if e[2] in found:
                d,r=found[e[2]]
                return d+e[1],r
        for p in self.live:
            self.w.charge('address',1)
            op,a,b,base=self.proofs[p]
            x=lookup(a)
            if op=='lit':
                if x and b in fixed:found[p]=x[0]-base,x[1]
                continue
            y=lookup(b)
            if op=='add':
                assert not (x and y)
                if x:found[p]=x[0]-base,x[1]
                if y:found[p]=y[0]-base,y[1]+self.weight(a,y[0])
            elif x and y:
                t=x[0]+y[0]
                r=0
                for j,size,v in self.blocks(a,b,t):
                    if j==x[0]:
                        found[p]=t-base,r+x[1]*v+y[1]
                        break
                    r+=size
                else:raise AssertionError("rank")
        out=lookup(self.root)
        if not out:raise ValueError("infeasible")
        return out
    def add(self,d,e,v):
        if not e[0]:return
        self.w.charge('arrivals',1,2000000)
        n,f=e
        x=(v[0],v[1]+f,v[2])
        d[n]=self.plus(d[n],x) if n in d else x
        self.w['peak']=max(self.w['peak'],len(d))
    def pair(self,a,b):
        out={}
        for i,x in a.items():
            self.w.charge('products',len(b),2000000)
            for j,y in b.items():
                edge=self.merge([([(i,0),(j,0)],0)])
                self.add(out,edge,self.times(x,y))
        return out
    def solve(self,a,seq,yes=set(),no=set()):
        if a.bad or yes&no or no&a.on or not yes<=a.channels.keys()|a.on:return None
        self.last=()
        self.phase='setup'
        buckets=[[] for i in range(len(seq)+1)]
        def put(d,p=-1):
            self.w.charge("factors",1,2000000)
            j=min(self.first[i] for i in d)
            assert j>p
            buckets[j].append(d)
        def put_edge(e):
            i,f=e
            assert i
            put({i:(0,f,0)})
        put_edge((1,a.base))
        for row in sorted(map(sorted,a.rows)):put_edge(self.clause(row))
        for j,i in sorted(a.channels.items()):
            if j in yes:put_edge(self.clause([i]))
            if j in no:put_edge(self.clause([-i]))
        for p,i in enumerate(seq):
            visible=i in a.visible
            self.phase="visible" if visible else "hidden"
            parts=buckets[p]
            buckets[p]=[]
            if not parts:parts=[{1:(0,0,0)}]
            parts.sort(key=len,reverse=True)
            while len(parts)>1:
                self.last=p,i,len(parts),len(parts[-1]),len(parts[-2]),len(self.nodes)
                d=self.pair(parts.pop(),parts.pop())
                if not d:return None
                parts.append(d)
                self.w.charge("sort",len(parts))
                parts.sort(key=len,reverse=True)
            out={}
            self.last=p,i,len(parts[0]),len(self.nodes)
            for n,v in parts[0].items():
                l,h=self.split((n,0),i)
                branches=[([l],a.cost[-i]),([h],a.cost[i])]
                if visible:
                    for sign,(edges,f) in zip((-i,i),branches):
                        self.add(out,self.merge([(edges,f)]),self.label(v,sign))
                else:self.add(out,self.merge(branches),v)
            if not out:return None
            put(out,p)
        ans=(0,0,0)
        for d in buckets[-1]:
            assert d.keys()=={1}
            ans=self.times(ans,d[1])
        self.model=a
        self.root=ans
        self.counts=self.eval(ans[:2])
        self.prune()
        return self.counts


