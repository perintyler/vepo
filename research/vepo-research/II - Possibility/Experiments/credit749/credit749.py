from allow748 import *
from clip743 import Clip
from series739 import precision
from peel745 import Peel
from sweep727 import UNIT
from types import SimpleNamespace
from collections import Counter

class Limited(Clip):
    peel=Peel.peel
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
            r=self.merge([([pair[j] for pair in parts],a.cost[t]) for j,t in enumerate((-i,i))],1)
            if not r[0]:return None
            assert self.first[r[0]]>k
            put(r)
        self.phase='visible'
        return buckets[len(seq)-len(a.visible):]

def solve(args,w,blocks=True,yes=set(),no=set()):
    ix=Nearest(*args)
    if not ix.count:return 0,0
    physical,rows,flags,payments,top=encode(*args[:4],ix.obs,w)
    fixed,tail=simplify_units(physical,w)
    outside=payments-set(map(abs,fixed))
    if blocks:
        active=reachable(frozenset(map(frozenset,tail)),w)
        minimum=optimizer(payments,w)
        total=len(payments&fixed)
        for part in components(active,w):
            local={abs(t) for c in part for t in c}&payments
            assert local<=outside
            outside-=local
            b=minimum(part)
            total+=b
            top,flag=mark(local,b+1,top,rows,w)
            if flag:outside.add(flag)
        assert total==ix.distance
        cap=1
    else:cap=ix.distance+1-len(fixed&payments)
    w['slack']=len(outside)

    simple,visible,fixed,expand=reduce_formula(rows,flags,w)
    seq=graded_order(simple,visible,expand,w)
    assert not outside&fixed
    obj=SimpleNamespace(bad=False,base=0,rows=simple,visible=visible,
        cost=Counter(expand[i] for i in outside if i in expand),
        channels={i-TRUE-1:t for i,t in expand.items() if i>TRUE},
        on={i-TRUE-1 for i in fixed if i>TRUE})
    precision(1)
    z=Limited(seq)
    try:
        buckets=z.prepare(obj,seq,yes,no)
        w["before"]=z.w["nodes"]
        t=z.finish(buckets)
        if t is None or t[0]>1:out=(0,0)
        elif t[0]==1:out=(0,t[1])
        else:out=t[1:]
        if not yes and not no:assert out[0]==ix.count
        return out
    finally:
        for k,v in z.w.items():w["dd_"+k]=v
def trial(key,args):
    prior=Path(__file__).parent.parent/'slack739/scope.log'
    values=set()
    for line in prior.read_text().splitlines():
        if line.startswith("ok "+str(key)+" 2 "):values.add(ast.literal_eval(line[len("ok "+str(key)+" 2 "):].split(")")[0]+")")[1:3])
    for mode in (True,):
        gc.collect()
        w=Budget()
        try:
            value=solve(args,w,mode)
            values.add(value)
            print("ok",key,mode,value,dict(w))
            assert len(values)==1
        except (OverflowError,RecursionError) as e:print('unknown',key,mode,str(e),dict(w))
if __name__=='__main__':
    for key,args in cases():
        if key in ['double','greedy',((8,0),0),((16,0),5),((16,0),7),((80,64),5),((32,24),7)]:trial(key,args)
