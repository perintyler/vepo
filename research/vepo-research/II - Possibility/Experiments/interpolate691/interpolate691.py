from reduce690 import *
from collections import defaultdict,deque,Counter
def observation(a):
    rows=set()
    for j,r in a.obs.items():
        b=6000+j
        for t in r:rows.add(clean((-b,t)))
        rows.add(clean((b,*(-i for i in r))))
    return rows-{(TRUE,)}
def side(i):return i if abs(i)>=6000 else i+3000*(1 if i>0 else -1)
class Lists:
    def __init__(self,a,H):
        assert max(a.x)<3000
        self.w=Work()
        self.edges=defaultdict(list)
        self.initial=[]
        O=observation(a)
        for ok,T in [(False,a.B|O),(True,H|O)]:
            for r in sorted({clean(q) for q in T}-{(TRUE,)}):
                if ok:r=tuple(map(side,r))
                self.w.charge('init',len(r),2000000)
                assert r and all(abs(i)<TRUE for i in r)
                if len(r)==1:self.initial.append((r[0],ok,r))
                else:
                    for t in r:self.edges[-t].append((ok,r))
    def explain(self,clause):
        w=self.w
        queue=deque([(-i,False,(-i,)) for i in clause]+self.initial)
        known={}
        while queue:
            t,ok,r=queue.popleft()
            if t in known:continue
            if -t in known:
                return self.trace(known,ok,r)
            known[t]=ok,r
            for pos,q in self.edges[t]:
                w.charge('read',len(q))
                if any(i in known for i in q):continue
                open_=[i for i in q if -i not in known]
                if not open_:return self.trace(known,pos,q)
                if len(open_)==1:queue.append((open_[0],pos,q))
    def trace(self,known,ok,r):
        used={-i for i in r}
        out=[]
        for t in reversed(known):
            if t not in used:continue
            positive,q=known[t]
            self.w.charge('trace',len(q))
            if abs(t)>=6000:out.append((t,not positive))
            used.remove(t)
            used.update(-i for i in q if i!=t)
        assert not used
        return tuple(reversed(out)),not ok
def compile_all(a,H,keep):
    engine=Lists(a,H)
    lists={}
    for r in sorted(keep):
        L=engine.explain(r)
        if L is not None:lists[r]=L
    missing=sorted(keep-lists.keys())
    print('compile',len(lists),len(missing),missing[:8],dict(engine.w))
    print('sizes',sorted(Counter(len(s) for s,b in lists.values()).items()),len(set(lists.values())))
    return lists
if __name__=='__main__':
    a,H,out=region()
    least,keep=trim(a,H,Work())
    lists=compile_all(a,H,keep)
    for r,L in sorted(lists.items())[:5]:print('one',r,L)
