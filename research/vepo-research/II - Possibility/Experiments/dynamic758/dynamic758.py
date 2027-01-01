from fixed756 import *
from moments729 import Moments,Reform,order,combine,cases,memory
from peel745 import Peel
from sweep727 import UNIT,EMPTY
from grade720 import ids
from heapq import heappop,heappush
from nearest_index import Nearest
from pathlib import Path
import gc,ast
import series739 as S
from moments729 import scale,atom

class Replan(Peel):
    def restrict_pair(self,e,i,depth=0):
        if depth>400:raise OverflowError("restrict depth")
        self.w.charge("restrict",1)
        n,d=e
        if self.first[n]>=self.pos[i]:return self.fork(e,i)
        key=("both",n,i)
        if key not in self.memo:
            self.w.charge("memo",1)
            j,l,h=self.nodes[n]
            x,y=self.restrict_pair(l,i,depth+1)
            v,w=self.restrict_pair(h,i,depth+1)
            self.memo[key]=self.mk(j,x,v),self.mk(j,y,w)
        a,b=self.memo[key]
        return scale(a,d),scale(b,d)

    def support(self,e):
        stack=[e[0]]
        seen=set()
        variables=set()
        while stack:
            n=stack.pop()
            if n<2 or n in seen:continue
            self.w.charge('scan',1)
            seen.add(n)
            i,a,b=self.nodes[n]
            variables.add(i)
            stack.extend((a[0],b[0]))
        self.w.charge('scope',len(variables),2000000)
        return frozenset(variables)

    def plan(self,vis,scopes):
        p=Budget()
        seq=graded_order(scopes,vis,{i:i for i in vis},p)
        for name,v in p.items():self.w["replan_"+name]=v
        return seq

    def finish(self,buckets):
        if buckets is None:return None
        factors=[e for b in self.convert(buckets) for e in b]
        prior=self.seq[len(self.seq)-len(buckets)+1:]
        vis=set(prior)
        scopes={self.support(e) for e in factors}
        self.w['width']=max(map(len,scopes),default=0)
        seq=self.plan(vis,scopes)
        self.w['changed']=sum(i!=j for i,j in zip(seq,prior))
        rank={i:k for k,i in enumerate(seq)}
        dest={0:len(seq),1:len(seq)}
        def first(n,depth=0):
            if depth>400:raise OverflowError("support depth")
            if n not in dest:
                self.w.charge("support",1)
                i,l,h=self.nodes[n]
                dest[n]=min(rank[i],first(l[0],depth+1),first(h[0],depth+1))
            return dest[n]
        buckets=[[] for _ in range(len(seq)+1)]
        for e in factors:buckets[first(e[0])].append(e)
        for p,i in enumerate(seq):
            self.last=p,i,len(self.nodes)
            parts=[self.restrict_pair(e,i) for e in buckets[p]]
            left=scale(self.prod([l for l,h in parts]),atom(self.cost[-i]))
            right=scale(self.prod([h for l,h in parts]),atom(self.cost[i]))
            r=self.op(False,left,right)
            if not r[0]:return None
            j=first(r[0])
            assert j>p
            self.w.charge("factors",1,2000000)
            buckets[j].append(r)
        n,d=self.prod(buckets[-1])
        if not n:return None
        assert n==1 and all(t.denominator==1 and t>=0 for t in d)
        return tuple(map(int,d))


class Dynamic(Replan):
    def __init__(self,seq):
        super().__init__(seq)
        self.masks=[0,0]
        self.heavy=[]
    def intern(self,node,p):
        n=super().intern(node,p)
        if self.phase!='visible' and n==len(self.masks):
            i,l,h=node
            m=(1<<i)|self.masks[l[0]]|self.masks[h[0]]
            self.w.charge("words",(m.bit_length()+63)//64,10000000)
            self.masks.append(m)
        return n
    def prepare(self,a,seq,yes=set(),no=set()):
        if a.bad or yes&no or no&a.on or not yes<=a.channels.keys()|a.on:return None
        self.phase="setup"
        self.last=()
        first=len(seq)-len(a.visible)
        hidden=seq[:first]
        assert set(seq[first:])==set(a.visible)
        mask=sum(1<<i for i in hidden)
        active={}
        incident={i:set() for i in hidden}
        buckets=[[] for _ in range(len(a.visible)+1)]
        queue=[]
        live={}
        def refresh(i):
            scope=0
            self.w.charge("union",len(incident[i]))
            for eid in incident[i]:scope|=self.masks[active[eid][0]]
            degree=(scope&~(1<<i)).bit_count()
            self.w.charge("push",1,2000000)
            live[i]=(degree,self.pos[i],i,self.w["push"])
            heappush(queue,live[i])
        def put(edge,allowed=None):
            self.w.charge("factors",1,2000000)
            s=self.masks[edge[0]]
            if allowed is not None:assert not s&~allowed
            if not s&mask:
                p=self.first[edge[0]]-first
                assert p>=0
                buckets[p].append(edge)
                return
            eid=self.w['factors']
            active[eid]=edge
            self.w.charge("incidences",(s&mask).bit_count(),2000000)
            for j in ids(s&mask):incident[j].add(eid)
        put((1,a.base))
        for row in sorted(map(sorted,a.rows)):put(self.clause(row))
        for j,i in sorted(a.channels.items()):
            if j in yes:put(self.clause([i]))
            if j in no:put(self.clause([-i]))
        for i in hidden:refresh(i)
        self.phase='hidden'
        self.cost=a.cost
        for k in range(first):
            while True:
                q=heappop(queue)
                deg,p,i,_=q
                if live.get(i)==q:break
            del live[i]
            self.w['different']+=int(k!=p)
            self.w['max_degree']=max(self.w['max_degree'],deg)
            before=len(self.nodes)
            self.last=k,i,before,deg,len(incident[i]),p
            affected=0
            parts=[]
            for eid in sorted(incident[i]):
                edge=active.pop(eid)
                s=self.masks[edge[0]]&~(1<<i)
                affected|=s
                for j in ids(s&mask):incident[j].remove(eid)
                c,l,h=self.peel(*self.split(edge,i))
                if not c[0]:return None
                if c!=UNIT:
                    self.w.charge("moved",1)
                    put(c,s)
                if l!=UNIT or h!=UNIT:parts.append((l,h))
            del incident[i]
            assert affected.bit_count()==deg
            r=self.merge([([pair[j] for pair in parts],a.cost[t]) for j,t in enumerate((-i,i))])
            if not r[0]:return None
            put(r,affected)
            self.heavy=sorted(self.heavy+[(len(self.nodes)-before,self.last)],reverse=True)[:3]
            for j in ids(affected&mask):refresh(j)
        assert not active
        self.phase='visible'
        return buckets
def solve(key,args,adjacent,yes=set(),no=set()):
    gc.collect()
    memory()
    a=Reform(args)
    seq=order(a)[0]
    z=Dynamic(seq)
    try:
        buckets=z.prepare(a,seq,yes,no)
        hidden=z.w["nodes"]
        t=z.finish(buckets)
        print('ok',key,adjacent,sorted(yes),sorted(no),hidden,dict(z.w),t)
        if not yes and not no:
            ix=Nearest(*args)
            assert t[2:]==(ix.distance,ix.count)
            prior=Path(__file__).parent.parent/'peel745/scope.log'
            for s in prior.read_text().splitlines():
                if s.startswith('ok '+str(key)+' '):assert t==ast.literal_eval(s[s.rindex('('):])
        return t
    except (OverflowError,RecursionError) as e:
        print('unknown',key,adjacent,z.phase,z.last,z.heavy,str(e),dict(z.w))
        return 'unknown'

sample=['double',((8,0),0),((8,0),8),((16,0),5),((16,0),7)]
if __name__=='__main__':
    for key,args in cases():
        if key in sample:
            solve(key,args,True)
