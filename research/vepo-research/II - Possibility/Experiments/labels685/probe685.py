from family684 import *
from nav661 import components
from functools import cache
class Task:
    def __init__(self,a,U):
        self.a=a
        self.U=set(U)
        self.goal={(c,frozenset(t^a.input)) for c,group in a.images().items() for t in group}
        self.seed=set().union(*(t for c,t in self.goal))
        assert self.seed<=self.U
        self.w=Work()
    def test(self,S):
        H,J=set(),set()
        for _ in range(64):
            h,j=set(),set()
            bad,solved=self.partial(S,H,J,h,j)
            if bad or solved:return bad
            assert h-H or j-J
            H.update(h)
            J.update(j)
        raise OverflowError('iterations')
    def partial(self,S,H,J,h,g):
        w=self.w
        w.charge('calls',1,512)
        a=self.a
        assert self.seed<=S<=self.U
        ids=sorted(S)
        sub=Pair(a.x,H,J,{i:a.D[i] for i in a.D if i in S},[a.K[i] for i in ids])
        bad=set()
        got=set()
        many=sum(node.count for node in sub.plans.values())>16
        if len(sub.plans)>512:raise OverflowError('prices')
        print('probe',len(S),len(H),len(J),sum(n.count for n in sub.plans.values()),sub.w['states'])
        for c,node in sorted(sub.plans.items()):
            for j in range(1 if many else node.count):
                u,v,out=sub.witness(c,j)
                tag=(c,frozenset(ids[k] for k in out^sub.input))
                got.add(tag)
                if tag not in self.goal:
                    w.charge("verify",sum(map(len,a.B))+sum(map(len,a.F)))
                    if not valid(u,a.B) or not valid(v,a.F):
                        h.update(r for r in a.B if not valid(u,[r]))
                        g.update(r for r in a.F if not valid(v,[r]))
                        continue
                    w.charge('incident',4*len(a.K))
                    edge=(labels(u,a.obs)^a.input)|(labels(v,a.obs)^a.input)
                    cut=frozenset((edge&self.U)-S)
                    assert cut
                    bad.add(cut)
        for key,n in sub.w.items():w.charge(key,n,{'cells':2000000,'states':200000,'terms':200000}.get(key,40000000))
        if not bad and got!=self.goal:assert h or g
        if many and not bad and not (h or g):raise OverflowError('unverified ties')
        return bad,not many and got==self.goal
def minimal(C,w):
    keep=[]
    for r in sorted(set(C),key=lambda r:(len(r),sorted(r))):
        w.charge("subsets",len(keep))
        if not any(q<=r for q in keep):keep.append(r)
    return frozenset(keep)
def optimize(t,verbose=False):
    w=Work()
    @cache
    def hit(C):
        w.charge('states',1,200000)
        w.charge('cells',sum(map(len,C)),2000000)
        if not C:return frozenset()
        parts=list(components(C))
        if len(parts)>1:return frozenset().union(*(hit(frozenset(G)) for _,G in parts))
        freq=Counter(i for r in C for i in r)
        edge=min(C,key=lambda r:(len(r),sorted(r)))
        best=None
        for i in sorted(edge,key=lambda v:(-freq[v],v)):
            w.charge("branches",1,1000000)
            option=hit(frozenset(r for r in C if i not in r))|{i}
            if best is None or len(option)<len(best):best=option
        return best
    C=frozenset()
    while True:
        S=t.seed|hit(C)
        failures=t.test(S)
        if verbose:print("step",len(S),len(C),sorted(map(len,failures))[:16],dict(t.w))
        if not failures:return S,C,w
        C=minimal(C|failures,w)
def task():
    a,cube=source()
    free={i for i,j in cube.readers}
    return Task(a,{i for i,q in a.obs.items() if not truth(a.x,free,q)})
if __name__=='__main__':
    t=task()
    print('setup',len(t.U),len(t.seed),sorted(t.seed))
    S,C,w=optimize(t,True)
    print('optimal',len(S),sorted(S),len(C),dict(w))
    print('cuts',sorted(map(sorted,C)))
