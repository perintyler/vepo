from weak678 import *
from collections import Counter
class Necessary:
    def __init__(self,a,b,w):
        self.next=max(a.x)+1
        self.names={}
        self.C=set()
        self.eq={}
        self.w=w
        for r in core(a,b):self.add(r)
        assert all(tuple(a.prices[i])==tuple(q) for i,q in a.D.items())
        for c,M in sorted(a.reference.items()):
            z,=M
            charge=Counter()
            paths=defaultdict(set)
            for p,q,n in a.K:
                if scope(q).isdisjoint(z):continue
                for r in [q,toggled(q,z)]:
                    v=self.name(r)
                    charge[v]+=n
                    paths[p].add(v)
            self.eq[c,1]=charge
            self.eq[c,0]=Counter(-self.name([-t for t in vals]) for vals in paths.values())
    def add(self,row):
        s=set(row)-{-TRUE}
        if TRUE in s or any(-t in s for t in s):return
        assert s
        self.w.charge("build",len(s),2000000)
        self.C.add(tuple(sorted(s)))
    def name(self,r):
        q=frozenset(r)-{TRUE}
        if -TRUE in q or any(-t in q for t in q):return -TRUE
        if not q:return TRUE
        if len(q)==1:return next(iter(q))
        if q not in self.names:
            j=self.next
            self.names[q]=j
            self.next+=1
            assert j<TRUE
            for t in q:self.add((-j,t))
            self.add((j,*(-i for i in q)))
        return self.names[q]
    def critical(self,a):
        for c,M in sorted(a.reference.items()):
            z,=M
            for i in sorted(z):
                small=z-{i}
                events=set()
                for r in sorted(a.F):
                    if i in scope(r):events.add(self.name([-t for t in toggled(r,small)]))
                for q in a.prices.values():
                    touched=scope(q)&z
                    if i in touched and len(touched)>=2:events.add(self.name(toggled(q,small)))
                self.add(events)
    def units(self):
        w=self.w
        pins={TRUE}
        for _ in range(200):
            state=simplify_units(sorted(self.C|{(t,) for t in pins}),w)
            if not state:return
            fixed,rows=state
            fixed.add(TRUE)
            extra=set()
            for (c,d),L in self.eq.items():
                bound=c[d]-sum(n for t,n in L.items() if t in fixed)
                unseen={abs(t) for t in L if t not in fixed and -t not in fixed}
                undecided={}
                for j in sorted(unseen):
                    bound-=min(L[j],L[-j])
                    if L[j]!=L[-j]:undecided[j if L[j]>L[-j] else -j]=abs(L[j]-L[-j])
                if bound<0 or sum(undecided.values())<bound:return
                keep=(1<<(bound+1))-1
                for j,n in undecided.items():
                    r=1
                    for i,k in undecided.items():
                        if i!=j and k<=bound:
                            w.charge("subset",(bound+64)//64)
                            r=(r|(r<<k))&keep
                    if not (r>>bound)&1:extra.add(j)
                    if n>bound or not (r>>(bound-n))&1:extra.add(-j)
            if not extra:return fixed,rows
            pins=fixed|extra
        raise OverflowError('rounds')

def inspect(a,b,p,w,crit):
    test=Necessary(a,b,w)
    if crit:test.critical(a)
    fixed,rows=test.units()
    residual=set(map(frozenset,rows))
    options={tuple(sorted(t for t in r if -t not in fixed)) for r in p if not fixed.intersection(r)}
    missing=sorted(t for t in options if frozenset(t) not in residual and all(-i not in t for i in t))
    print('closure',crit,len(test.C),len(test.names),len(fixed&a.x.keys())+sum(-i in fixed for i in a.x),len(rows),len(missing),missing[:15],dict(w))
    print('missing',sorted(t for t, in ((r[0],) for r in missing if len(r)==1)))
    assert all(holds(a.x,i) for i in fixed if abs(i) in a.x)
if __name__=='__main__':
    a,b=anchor()
    p=predicates(a,b,*cached(),Work())[0]
    for crit in [False,True]:inspect(a,b,p,Work(),crit)
