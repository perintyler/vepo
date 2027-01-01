from series739 import Series,Reform,order,precision,memory,cases
from sweep727 import EMPTY,shift
from nearest_index import Nearest
from pathlib import Path
import gc,ast

class Clip(Series):
    def __init__(self,seq):
        super().__init__(seq)
        self.high=[0,0]
    def intern(self,node,p):
        n=super().intern(node,p)
        if self.phase!='visible' and n==len(self.high):
            self.high.append(max(v+self.high[m] for m,v in node[1:] if m))
        return n
    def merge(self,groups,cap,depth=0):
        if depth>400:raise OverflowError('fuse depth')
        self.w.charge('fuse',1)
        choices=[]
        for edges,cost in groups:
            self.w.charge("edge",len(edges))
            if any(not n for n,f in edges):continue
            cost+=sum(f for n,f in edges)
            if cost>cap:
                self.w.charge("cut",1)
                continue
            ns=tuple(sorted(n for n,f in edges if n!=1))
            choices.append((cost,ns))
        if not choices:return EMPTY
        choices.sort()
        if len(choices)==2 and choices[0][1]==choices[1][1]:choices.pop()
        shift0=choices[0][0]
        if not choices[0][1]:return (1,shift0)
        if len(choices)==1 and len(choices[0][1])==1 and self.high[choices[0][1][0]]+shift0<=cap:return choices[0][1][0],shift0
        sig=tuple((fee-shift0,ns) for fee,ns in choices)
        limit=min(cap-shift0,max(f+sum(self.high[n] for n in ns) for f,ns in sig))
        key=limit,sig
        if key not in self.memo:
            self.w.charge("memo",1)
            self.w.charge("cells",1+sum(2+len(ns) for f,ns in sig),2000000)
            p=min(self.first[n] for f,ns in sig for n in ns)
            i=self.seq[p]
            sub=[[],[]]
            for f,ns in sig:
                parts=[self.split((n,0),i) for n in ns]
                for j in [0,1]:sub[j].append(([t[j] for t in parts],f))
            self.memo[key]=self.make(i,self.merge(sub[0],limit,depth+1),self.merge(sub[1],limit,depth+1))
        return shift(self.memo[key],shift0)
    def prepare(self,a,seq,T,yes=set(),no=set()):
        if a.bad or yes&no or no&a.on or not yes<=a.channels.keys()|a.on:return None
        self.phase="setup"
        self.hidden=None
        buckets=[[] for _ in range(len(seq)+1)]
        def put(edge):
            self.w.charge("factors",1,2000000)
            buckets[self.first[edge[0]]].append(edge)
        put((1,a.base))
        for row in sorted(map(sorted,a.rows)):put(self.clause(row))
        for j,i in sorted(a.channels.items()):
            if j in yes:put(self.clause([i]))
            if j in no:put(self.clause([-i]))
        self.phase='hidden'
        self.cost=a.cost
        self.limit=T
        self.lb=a.base+sum(min(a.cost[i],a.cost[-i]) for i in seq)
        self.initial=self.lb
        for k,i in enumerate(seq):
            if i in a.visible:break
            self.last=k,i,len(self.nodes)
            parts=[self.split(edge,i) for edge in buckets[k]]
            spent=sum(f for n,f in buckets[k])+min(a.cost[i],a.cost[-i])
            cap=T-self.lb+spent
            r=self.merge([([pair[j] for pair in parts],a.cost[t]) for j,t in enumerate((-i,i))],cap)
            if not r[0]:return None
            assert self.first[r[0]]>k
            assert r[1]>=spent
            self.lb+=r[1]-spent
            put(r)
        self.phase='visible'
        return buckets[len(seq)-len(a.visible):]


def trial(key,args):
    gc.collect()
    memory()
    nearest=Nearest(*args)
    d=nearest.distance
    assert d is not None
    a=Reform(args)
    seq=order(a)[0]
    z=Clip(seq)
    precision(1)
    try:
        buckets=z.prepare(a,seq,d+1)
        hidden=z.w["nodes"]
        out=z.finish(buckets)
        assert out and out[:2]==(d,nearest.count)
        prior=Path(__file__).parent.parent/'slack739/scope.log'
        for line in prior.read_text().splitlines():
            if line.startswith('ok '+str(key)+' 2 '):
                expected=ast.literal_eval(line[len('ok '+str(key)+' 2 '):].split(')')[0]+')')
                assert out==expected[:3]
        print("ok",key,out,hidden,z.initial,z.lb,dict(z.w),dict(nearest.work))
    except (OverflowError,RecursionError) as e:
        print("unknown",key,d,z.phase,z.last,z.initial,z.lb,str(e),dict(z.w))
if __name__=='__main__':
    for key,args in cases():trial(key,args)
