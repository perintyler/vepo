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
        return {d+j:t for j,t in enumerate(values[r]) if t}
    def add(self,d,e,v):
        if not e[0]:return
        self.w.charge('arrivals',1,2000000)
        n,f=e
        x=self.times(v,(0,f))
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
            put({i:(0,f)})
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
            if not parts:parts=[{1:(0,0)}]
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
                    for edges,f in branches:self.add(out,self.merge([(edges,f)]),v)
                else:self.add(out,self.merge(branches),v)
            if not out:return None
            put(out,p)
        ans=(0,0)
        for d in buckets[-1]:
            assert d.keys()=={1}
            ans=self.times(ans,d[1])
        return self.eval(ans)

def stats(t):
    return sum(t.values()),sum(d*c for d,c in t.items()),min(t),t[min(t)]
def query(key,args,yes=set(),no=set()):
    gc.collect()
    memory()
    a=Reform(args)
    seq=biased(a,2)[0]
    z=Spectrum(seq)
    try:
        t=z.solve(a,seq,yes,no)
        if not yes and not no:
            parent=Path(__file__).parent.parent
            def lines(run):
                return (parent/run/'scope.log').read_text().splitlines()
            prior=next(s for s in lines('delay761') if s.startswith('ok '+str(key)+' 2 '))
            assert stats(t)==ast.literal_eval(prior[prior.rindex('('):])
            ix=Nearest(*args)
            assert (ix.distance,ix.count)==stats(t)[2:]
            for run in ('plan757','radius756'):
                for line in lines(run):
                    prefix='ok '+str(key)+' '
                    if line.startswith(prefix):
                        s=line[len(prefix):]
                        k=int(s.split()[0])
                        expected=ast.literal_eval(s[s.index('('):s.index(')')+1])
                        assert tuple(t.get(min(t)+j,0) for j in range(k+1))==expected
                        z.w['prefix']+=1
        mode=max(t,key=t.get)
        print('ok',key,sorted(yes),sorted(no),min(t),max(t),len(t),mode,dict(z.w),list(t.values()) if len(t)==max(t)+1-min(t) else t)
        return t
    except (OverflowError,RecursionError) as e:
        print('unknown',key,str(e),dict(z.w))
        return 'unknown'
if __name__=='__main__':
    for key,args in cases():query(key,args)
