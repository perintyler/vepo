from fixed756 import *
import series739 as S
from series739 import scale,atom

class Replan(Uncut):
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

def solve(args,w,k,mode='B',yes=set(),no=set()):
    ix=Nearest(*args)
    if not ix.count:return (0,)*(k+1)
    physical,rows,flags,payments,top=encode(*args[:4],ix.obs,w)
    fixed,tail=simplify_units(physical,w)
    outside=payments-set(map(abs,fixed))
    blocks=[]
    if mode!='A':
        active=reachable(frozenset(map(frozenset,tail)),w)
        minimum=optimizer(payments,w)
        total=len(payments&fixed)
        for part in components(active,w):
            local={abs(t) for c in part for t in c}&payments
            assert local<=outside
            outside-=local
            b=minimum(part)
            total+=b
            blocks.append((b,local))
        assert total==ix.distance
        cap=1
    else:cap=ix.distance+1-len(fixed&payments)
    w['slack']=len(outside)

    blocks.append((0,outside))
    extra=Budget()
    try:learn(rows,blocks,extra,k)
    finally:
        for metric,n in extra.items():w["learn_"+metric]=n
    simple,visible,fixed,expand=reduce_formula(rows,flags,w)
    seq=graded_order(simple,visible,expand,w)
    excess=mode in 'CD'
    if not excess:outside=payments
    obj=SimpleNamespace(bad=False,base=len(outside&fixed),rows=simple,visible=visible,
        cost=Counter(expand[i] for i in outside if i in expand),
        channels={i-TRUE-1:t for i,t in expand.items() if i>TRUE},
        on={i-TRUE-1 for i in fixed if i>TRUE})
    precision(k)
    z=(Limited if mode=="D" else Replan)(seq)
    try:
        buckets=z.prepare(obj,seq,yes,no)
        w["before"]=z.w["nodes"]
        t=z.finish(buckets)
        if t and not excess:t=(t[0]-ix.distance,)+t[1:]
        assert t is None or t[0]>=0
        out=(0,)*(k+1) if t is None or t[0]>k else (0,)*t[0]+t[1:k+2-t[0]]
        if not yes and not no:assert out[0]==ix.count
        return out
    finally:
        if hasattr(z,"last"):w["at"]=z.last[0]
        for k,v in z.w.items():w["dd_"+k]=v


def trial(key,args):
    root=Path(__file__).parent.parent
    prior=(root/"dual753/uniform.log").read_text()
    first=None
    for k in (2,4):
        if k==2 and key not in ['double','greedy',((8,0),0),((16,0),5)]:continue
        if k==4 and key not in ['double','greedy',((8,0),0),((8,0),8),((16,0),5),((80,64),5)]:continue
        gc.collect()
        memory()
        w=Budget()
        try:
            t=solve(args,w,k)
            print("ok",key,k,t,sum(w["learn_force"+str(i)] for i in range(4)),w['before'],w['dd_nodes'],dict(w))
            assert 'ok '+str(key)+' '+str(t[:2])+' ' in prior
            for s in (root/'radius756/scope.log').read_text().splitlines():
                prefix='ok '+str(key)+' '+str(k)+' '
                if s.startswith(prefix):assert ast.literal_eval(s[len(prefix):].split(")")[0]+")")==t
            if k==2:first=t
            if first:assert t[:3]==first
        except (OverflowError,RecursionError) as e:print("unknown",key,k,str(e),dict(w))
if __name__=='__main__':
    for key,args in cases():trial(key,args)
