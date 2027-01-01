from separator759 import *
from dense720 import atom,times,combine
from fuse726 import Fuse
from moments729 import bounded

class Histogram(Fuse):
    def add(self,d,e,v):
        if not e[0]:return
        self.w.charge('arrivals',1,2000000)
        n,f=e
        d[n]=bounded(combine(d.get(n),times(v,atom(f)),False))
        self.w['peak']=max(self.w['peak'],len(d))
    def pair(self,a,b):
        out={}
        for i,x in a.items():
            self.w.charge('products',len(b),2000000)
            for j,y in b.items():
                edge=self.merge([([(i,0),(j,0)],0)])
                self.add(out,edge,bounded(times(x,y)))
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
            put({i:atom(f)})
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
            if not parts:parts=[{1:atom(0)}]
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
        ans=atom(0)
        for d in buckets[-1]:
            assert d.keys()=={1}
            ans=bounded(times(ans,d[1]))
        return ans

def solve(key,args,yes=set(),no=set()):
    gc.collect()
    memory()
    a=Reform(args)
    seq,wide,_,_,w=order(a,False)
    z=Histogram(seq)
    try:
        t=z.solve(a,seq,yes,no)
        print("ok",key,sorted(yes),sorted(no),wide,dict(w),dict(z.w),t)
        if not yes and not no:
            ix=Nearest(*args)
            assert t[2:]==(ix.distance,ix.count)
            prior=Path(__file__).parent.parent/'peel745/scope.log'
            for s in prior.read_text().splitlines():
                if s.startswith('ok '+str(key)+' '):assert t==ast.literal_eval(s[s.rindex('('):])
        return t
    except (OverflowError,RecursionError) as e:
        print("unknown",key,wide,z.phase,z.last,str(e),dict(z.w))
        return 'unknown'
if __name__=='__main__':
    for key,args in cases():
        if key in ['double',((8,0),0),((8,0),8),((16,0),5),((16,0),7),((80,64),5)]:solve(key,args)

