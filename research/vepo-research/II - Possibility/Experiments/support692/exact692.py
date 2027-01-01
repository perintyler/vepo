from disjoint692 import *
S=upper()
class Lists:
    def __init__(self,a,H):
        assert max(a.x)<3000
        self.w=Work()
        self.edges=defaultdict(list)
        self.initial=[]
        O=observation(a)
        for ok,T in [(False,a.B|O),(True,H|{q for q in O if scope(q)&S})]:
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
            if abs(t) in S:out.append((t,not positive))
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

def evidence(a,V):
    seen=set()
    w=Work()
    count=Counter()
    for log,prefix in [('main','pair'),('disjoint','extraPair')]:
        for line in Path(__file__).with_name(log+'.log').read_text().splitlines():
            if not line.startswith(prefix+' '):continue
            _,id,rest=line.split(' ',2)
            args=json.loads('['+rest.replace('] [','],[')+']')
            x,y=(toggle(a.x,set(s)) for s in args[-2:])
            w.charge('verify',2*(sum(map(len,a.B))+2*len(a.obs)+sum(map(len,V))))
            assert valid(x,a.B) and valid(y,a.B)
            u,v=labels(x,a.obs),labels(y,a.obs)
            diff=bits(u^v)
            assert diff&S=={6000+int(id)} and not seen&diff
            assert guard(V,u) and not guard(V,v)
            seen.update(diff)
            count[len(diff)]+=1
    assert seen&S==S and sum(count.values())==len(S)==374
    print('verify',dict(sorted(count.items())),len(seen),dict(w))
def exact():
    a,H,out=region()
    least,keep=trim(a,H,Work())
    import interpolate691
    V=check(a,H,keep,interpolate691.compile_all(a,H,keep))
    L=compile_all(a,H,V)
    assert L.keys()==V
    W=check(a,H,V,L)
    assert S=={abs(t) for q in W for t in q}
    evidence(a,W)
    return a,W
if __name__=='__main__':exact()
