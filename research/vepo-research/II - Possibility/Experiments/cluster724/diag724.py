from probe722 import *
from pathlib import Path
import ast

class Trace(ADD):
    def __init__(self,seq,view):
        super().__init__(seq)
        self.level={i:j for j,i in enumerate(view)}
        assert len(self.level)==len(view)==len(seq)
        self.peak=(0,)
        self.delta=(0,)
        self.last=None
    def size(self,r,visible):
        stack=[r[0]]
        seen=set()
        dom=set()
        while stack:
            n=stack.pop()
            if n in seen or not n:continue
            seen.add(n)
            row=self.nodes[n]
            if row[0]:
                dom.add(row[0])
                stack.extend((row[1][0],row[2][0]))
        self.w.charge("diag",len(seen))
        return len(seen),len(dom),len(dom-visible)
    def solve(self,a,seq,yes=set(),no=set()):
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
        for k,i in enumerate(seq):
            self.phase="sum" if i in a.visible else "min"
            if self.phase=="sum" and self.hidden is None:self.hidden=dict(self.w)
            start=len(self.nodes)
            self.last=(k,i,len(buckets[k]),start)
            parts=[self.split(edge,i) for edge in buckets[k]]
            left=shift(self.product([l for l,h in parts]),a.cost[-i])
            right=shift(self.product([h for l,h in parts]),a.cost[i])
            r=self.apply(self.phase,left,right)
            if not r[0]:return None
            assert self.first[r[0]]>k
            put(r)
            n,scope,hidden=self.size(r,a.visible)
            self.peak=max(self.peak,(n,scope,hidden,i))
            self.delta=max(self.delta,(len(self.nodes)-start,n,scope,hidden,i))
        return self.value(self.product(buckets[-1]))


def views(a):
    graded=order(a)[0]
    plain=order(a,False)[0]
    near=defaultdict(set)
    for c in a.rows:
        h={abs(t) for t in c}-a.visible
        for t in map(abs,c):
            if t in a.visible:near[t].update(h)
    pos={v:i for i,v in enumerate(graded)}
    def owner(v):
        return (min((pos[i] for i in near.get(v,())),default=pos[v]),pos[v])
    return graded,plain,plain[::-1],sorted(graded,key=owner)

def trial(key,args):
    a=Reform(args)
    ordered=views(a)
    seq=ordered[0]
    line="ok "+str(key)+" "
    prior=(Path(__file__).parent.parent/'probe722/scope.log').read_text()
    results={ast.literal_eval(s[len(line):].split(' {')[0]) for s in prior.splitlines() if s.startswith(line)}
    for j,view in enumerate(ordered):
        z=Trace(seq,view)
        try:
            t=z.solve(a,seq)
            results.add(t)
            print("ok",j,key,z.peak,z.delta,z.w["nodes"],z.w["apply"],t)
        except (OverflowError,RecursionError) as e:
            print("unknown",j,key,z.peak,z.delta,z.last,z.phase,str(e))
    assert len(results)<=1
if __name__=='__main__':
    for key,args in cases():trial(key,args)
