from fuse726 import *
class Sweep(Fuse):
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
            parts=[self.split(edge,i) for edge in buckets[k]]
            r=self.merge([([pair[j] for pair in parts],a.cost[t]) for j,t in enumerate((-i,i))])
            if not r[0]:return None
            assert self.first[r[0]]>k
            put(r)
        self.phase='visible'
        return buckets[len(seq)-len(a.visible):]

    def stream(self,buckets):
        if buckets is None or any(not n for n,f in buckets[-1]):return None
        states={():atom(sum(f for n,f in buckets[-1]))}
        start=len(self.seq)-len(buckets)+1
        self.peak=(0,)
        for p,factors in enumerate(buckets[:-1],start):
            i=self.seq[p]
            step={}
            extra=sum(f for n,f in factors)
            new=tuple(n for n,f in factors)
            self.peak=max(self.peak,(len(states),p))
            self.last=p,i,len(states)
            for ns,r in states.items():
                live=ns+new
                self.w.charge("turn",len(live)+1)
                for branch,t in enumerate((-i,i),1):
                    out=[]
                    delta=extra+self.cost[t]
                    for n in live:
                        if self.first[n]>p:out.append(n)
                        else:
                            assert self.first[n]==p
                            k,f=self.nodes[n][branch]
                            if not k:break
                            delta+=f
                            if k!=1:out.append(k)
                    else:
                        key=tuple(sorted(out))
                        if key not in step:
                            self.w.charge("memo",1)
                            self.w.charge("cells",len(out)+1,2000000)
                        step[key]=combine(step.get(key),times(r,atom(delta)),False)
            states=step
            if not states:return None
        assert set(states)=={()}
        return states[()]

    def contract(self,buckets):
        if buckets is None:return None
        buckets=[b.copy() for b in buckets]
        start=len(self.seq)-len(buckets)+1
        for p,factors in enumerate(buckets[:-1],start):
            i=self.seq[p]
            self.last=p,i,len(self.nodes)
            parts=[self.split(edge,i) for edge in factors]
            left=shift(self.product([l for l,h in parts]),self.cost[-i])
            right=shift(self.product([h for l,h in parts]),self.cost[i])
            r=self.apply("sum",left,right)
            if not r[0]:return None
            assert self.first[r[0]]>p
            self.w.charge("factors",1,2000000)
            buckets[self.first[r[0]]-start].append(r)
        return self.value(self.product(buckets[-1]))

def both(key,args):
    gc.collect()
    memory()
    a=Reform(args)
    seq=order(a)[0]
    z=Sweep(seq)
    buckets=z.prepare(a,seq)
    initial=Limit(z.w)
    expected=set()
    for line in (Path(__file__).parent.parent/"residency725/scope.log").read_text().splitlines():
        if line.startswith('ok '+str(key)+' '):expected.add(ast.literal_eval(line[line.rindex('('):]))
    for method in [z.stream,z.contract]:
        z.w=Limit(initial)
        try:
            t=method(buckets)
            assert t
            expected.add(t)
            print("ok",method.__name__,key,dict(z.w),t)
        except (OverflowError,RecursionError) as e:
            print("unknown",method.__name__,key,z.last,str(e),dict(z.w))
        assert len(expected)<=1
if __name__=='__main__':
    prior=(Path(__file__).parent.parent/"fuse726/scope.log").read_text()
    for key,args in cases():
        if 'unknown '+str(key)+' hidden ' not in prior:both(key,args)
