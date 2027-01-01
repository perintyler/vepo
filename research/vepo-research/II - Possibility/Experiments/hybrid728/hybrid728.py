from sweep727 import *
class Hybrid(Sweep):
    def hybrid(self,buckets,tail):
        if buckets is None:return None
        buckets=[b.copy() for b in buckets]
        start=len(self.seq)-len(buckets)+1
        for p,factors in enumerate(buckets[:-1-tail],start):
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
        self.phase='tail'
        self.boundary=dict(self.w)
        pending=[edge for bucket in buckets[-tail-1:] for edge in bucket]
        needed=set()
        work=[n for n,f in pending]
        while work:
            n=work.pop()
            if n<2 or n in needed or not self.nodes[n][0]:continue
            needed.add(n)
            i,l,h=self.nodes[n]
            assert self.pos[i]>=len(self.seq)-tail
            work.extend((l[0],h[0]))
        self.masks={}
        for n in sorted(needed):
            i,l,h=self.nodes[n]
            self.w.charge("mask",tail)
            self.masks[n]=(1<<self.pos[i])|self.masks.get(l[0],0)|self.masks.get(h[0],0)
        self.w.charge("live",len(needed))
        return self.count(pending,((1<<tail)-1)<<(len(self.seq)-tail),0,0)
    def count(self,edges,scope,fee,depth):
        if depth>400:raise OverflowError("count depth")
        self.w.charge('terms',len(edges))
        if any(not n for n,f in edges):return None
        base=atom(fee)
        ns=[]
        active=0
        for n,f in edges:
            if self.nodes[n][0]:
                active|=self.masks[n]
                ns.append(n)
                if f:base=times(base,atom(f))
            else:base=times(base,self.value((n,f)))
        assert not active&~scope
        base=times(base,self.free(scope^active))
        return times(base,self.visit(tuple(sorted(ns)),active,depth)) if ns else base

def trial(key,args):
    gc.collect()
    memory()
    a=Reform(args)
    seq=order(a)[0]
    prior=(Path(__file__).parent.parent/'residency725/scope.log').read_text()
    values={ast.literal_eval(l[l.rindex('('):]) for l in prior.splitlines() if l.startswith('ok '+str(key)+' ')}
    for tail in [min(224,(len(a.visible)+2)//3)] if values else [224,320]:
        z=Hybrid(seq)
        try:
            b=z.prepare(a,seq)
            t=z.hybrid(b,tail)
            assert t
            values.add(t)
            print('ok',key,tail,dict(z.w),t)
        except (OverflowError,RecursionError) as e:
            print('unknown',key,tail,z.phase,z.last,str(e),dict(z.w))
        del z
    assert len(values)<=1

if __name__=='__main__':
    prior=(Path(__file__).parent.parent/"fuse726/scope.log").read_text()
    for key,args in cases():
        if 'unknown '+str(key)+' hidden ' not in prior:trial(key,args)
