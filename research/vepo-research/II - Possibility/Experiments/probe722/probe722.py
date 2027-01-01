from sym721 import *

class Prop:
    def __init__(self,rows,w):
        self.w=w
        self.adj=defaultdict(list)
        self.active=set()
        self.units=set()
        for c in rows:self.add(frozenset(c))
    def add(self,c):
        if c in self.active:return
        self.w.charge('installed',len(c),2000000)
        self.active.add(c)
        if len(c)==1:self.units.update(c)
        for t in c:self.adj[t].append(c)
    def propagate(self,pins):
        todo=list(self.units)+list(pins)
        fixed=set()
        while todo:
            t=todo.pop()
            if t in fixed:continue
            if -t in fixed:return None
            fixed.add(t)
            for c in self.adj[-t]:
                self.w.charge('prop',len(c))
                if c not in self.active or fixed.intersection(c):continue
                free=[i for i in c if -i not in fixed]
                if not free:return None
                if len(free)==1:todo.append(free[0])
        return fixed
    def probe(self):
        out=set()
        for i in sorted(set(map(abs,self.adj))):
            a=self.propagate([i])
            b=self.propagate([-i])
            if a is None and b is None:return None
            if a is None or b is None:
                out.add(frozenset([i if b is None else -i]))
                continue
            for j in a&b:out.add(frozenset([j]))
            for j in a:
                if abs(j)<i and -j in b:
                    out.update((frozenset((-i,j)),frozenset((i,-j))))
            self.w.charge('probe',len(a)+len(b),2000000)
        return out
    def simplify(self):
        for c in sorted(self.active,key=lambda r:(-len(r),sorted(r))):
            if len(c)<=1:continue
            self.active.remove(c)
            if self.propagate([-t for t in c]) is None:
                self.w.charge('removed',1)
                continue
            self.active.add(c)
            # Each replacement is proved with the current CNF including c.
            tail=c
            for t in sorted(c):
                if len(tail)<3:break
                if self.propagate([-i for i in tail if i!=t]) is None:
                    tail=tail-{t}
                    self.w.charge('shortened',1)
            if c!=tail:
                self.active.remove(c)
                self.add(tail)
        return self.active

class Reform:
    def __init__(self,args,merge=True):
        w=self.w=Work()
        rows,cost,flags=exact(args,w)
        self.bad=True
        s=simplify_units(rows,w)
        if not s:return
        fixed,tail=s
        extra=Prop(tail,w).probe()
        if extra is None:return
        s=simplify_units(set(rows)|extra,w)
        if not s:return
        fixed,tail=s
        self.fixed=fixed
        V={abs(t) for c in tail for t in c}
        # Free, unprojected variables have zero minimum extra fee.
        assert all(i in V or i in fixed or -i in fixed for i in flags)
        rep=scc(V,tail,w) if merge else {t:t for i in V for t in (i,-i)}
        if rep is None:return
        self.bad=False
        self.rep=rep
        self.V={abs(rep[i]) for i in V}
        self.base=len(cost & fixed)
        self.cost=Counter(rep[i] for i in cost&V)
        self.channels={j:rep[i] for i,j in flags.items() if i in V}
        self.on={flags[i] for i in flags.keys()&fixed}
        self.visible=set(map(abs,self.channels.values()))
        self.rows=set()
        for c in tail:
            row=frozenset(rep[i] for i in c)
            if not any(-i in row for i in row):self.rows.add(row)

        self.before=len(self.rows)
        self.rows=Prop(self.rows,w).simplify()

def run(key,args):
    a=Reform(args)
    assert not a.bad
    seq,width,cells,boundary,_=order(a)
    print('width',key,len(a.V),len(a.visible),boundary,width,a.before,len(a.rows),dict(a.w))
    z=ADD(seq)
    try:
        r=z.solve(a,seq)
        assert r
        print('ok',key,r,z.hidden,dict(z.w))
    except (OverflowError,RecursionError) as e:print('unknown',key,z.phase,str(e),z.hidden,dict(z.w))
if __name__=='__main__':
    for key,args in cases():run(key,args)
