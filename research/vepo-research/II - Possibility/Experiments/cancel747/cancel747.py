from moments729 import Moments,Reform,order,combine,cases,memory
from sweep727 import EMPTY,UNIT,shift
from nearest_index import Nearest
from pathlib import Path
import gc,ast

class Peel(Moments):
    def peel(self,a,b,depth=0):
        if depth>400:raise OverflowError("peel depth")
        self.w.charge("peel",1)
        if not a[0]:return b,EMPTY,UNIT
        if not b[0]:return a,UNIT,EMPTY
        m=min(a[1],b[1])
        a,b=shift(a,-m),shift(b,-m)
        if a==UNIT or b==UNIT:return (1,m),a,b
        if a[0]==b[0]:return (a[0],m),(1,a[1]),(1,b[1])
        key=('peel',a,b)
        if key not in self.memo:
            self.w.charge('memo',1)
            i=self.seq[min(self.first[a[0]],self.first[b[0]])]
            l,h=self.split(a,i)
            x,y=self.split(b,i)
            u=self.peel(l,x,depth+1)
            v=self.peel(h,y,depth+1)
            self.memo[key]=tuple(self.make(i,s,t) for s,t in zip(u,v))
        c,l,h=self.memo[key]
        return shift(c,m),l,h
    def prepare(self,a,seq,yes=set(),no=set()):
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
        for k,i in enumerate(seq):
            if i in a.visible:break
            self.last=k,i,len(self.nodes)
            parts=[]
            for edge in buckets[k]:
                c,l,h=self.peel(*self.split(edge,i))
                if not c[0]:return None
                if c!=UNIT:
                    assert self.first[c[0]]>k
                    self.w.charge("moved",1)
                    put(c)
                if l!=UNIT or h!=UNIT:parts.append((l,h))
            left=[l for l,h in parts if l!=UNIT]
            right=[h for l,h in parts if h!=UNIT]
            if a.cost[-i]:left.append((1,a.cost[-i]))
            if a.cost[i]:right.append((1,a.cost[i]))
            pairs=len(left)*len(right)
            if pairs<=len(left)+len(right)+3:
                self.w.charge("pairs",pairs,2000000)
                for j in range(len(left)):
                    for t in range(len(right)):
                        if left[j]==UNIT:break
                        if right[t]==UNIT:continue
                        c,left[j],right[t]=self.peel(left[j],right[t])
                        if not c[0]:return None
                        if c!=UNIT:
                            assert self.first[c[0]]>k
                            put(c)
                continue
            self.w.charge("fallback",1)
            r=self.merge([([pair[j] for pair in parts],a.cost[t]) for j,t in enumerate((-i,i))])
            if not r[0]:return None
            assert self.first[r[0]]>k
            put(r)
        self.phase='visible'
        return buckets[len(seq)-len(a.visible):]

def solve(key,args,adjacent,yes=set(),no=set()):
    gc.collect()
    memory()
    a=Reform(args)
    seq=order(a)[0]
    z=Peel(seq)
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
        print('unknown',key,adjacent,z.phase,z.last,str(e),dict(z.w))
        return 'unknown'

sample=['double','greedy',((8,0),0),((16,0),5),((16,0),7),((80,64),5)]
if __name__=='__main__':
    for key,args in cases():
        if key in sample:
            solve(key,args,True)
