from diag724 import *
import resource,gc
def memory():
    if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>360*1024**2:raise OverflowError("rss")

class Limit(Work):
    def charge(self,key,n,limit=40000000):
        if key in ("nodes","memo"):
            if not self[key]%2048:memory()
            limit=160000 if key=="nodes" else 260000
        super().charge(key,n,limit)

class Live(Trace):
    def __init__(self,seq,view):
        super().__init__(seq,view)
        self.w=Limit()
        self.refs={}
        self.maximum=(0,)
    def ref(self,n,d):
        stack=[n]
        while stack:
            i=stack.pop()
            if not i:continue
            self.w.charge('ref',1)
            old=self.refs.get(i,0)
            new=old+d
            assert new>=0
            if new:self.refs[i]=new
            else:del self.refs[i]
            if bool(old)!=bool(new):
                row=self.nodes[i]
                if row[0]:stack.extend((row[1][0],row[2][0]))
    def measure(self,buckets,k):
        self.maximum=max(self.maximum,(len(self.refs),k,len(self.nodes)))
        if k%97==0 or k in (-1,len(buckets)-2):
            stack=[n for b in buckets for n,f in b]
            seen=set()
            while stack:
                i=stack.pop()
                if not i or i in seen:continue
                seen.add(i)
                row=self.nodes[i]
                if row[0]:stack.extend((row[1][0],row[2][0]))
            assert seen==self.refs.keys()
    def solve(self,a,seq,yes=set(),no=set()):
        if a.bad or yes&no or no&a.on or not yes<=a.channels.keys()|a.on:return None
        self.phase="setup"
        self.hidden=None
        buckets=[[] for _ in range(len(seq)+1)]
        def put(edge):
            self.w.charge("factors",1,2000000)
            self.ref(edge[0],1)
            buckets[self.first[edge[0]]].append(edge)
        put((1,a.base))
        for row in sorted(map(sorted,a.rows)):put(self.clause(row))
        for j,i in sorted(a.channels.items()):
            if j in yes:put(self.clause([i]))
            if j in no:put(self.clause([-i]))
        self.measure(buckets,-1)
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
            for edge in buckets[k]:self.ref(edge[0],-1)
            buckets[k]=[]
            self.measure(buckets,k)
            n,scope,hidden=self.size(r,a.visible)
            self.peak=max(self.peak,(n,scope,hidden,i))
            self.delta=max(self.delta,(len(self.nodes)-start,n,scope,hidden,i))
        return self.value(self.product(buckets[-1]))


def trial(key,args):
    gc.collect()
    memory()
    a=Reform(args)
    seq=order(a)[0]
    z=Live(seq,seq)
    try:
        t=z.solve(a,seq)
        assert t
        prefix="ok "+str(key)+" "
        prev=(Path(__file__).parent.parent/'probe722/scope.log').read_text()
        for line in prev.splitlines():
            if line.startswith(prefix):
                assert t==ast.literal_eval(line[len(prefix):].split(" {")[0])
        print("ok",key,z.maximum,z.peak,z.delta,z.w["nodes"],z.w["memo"],z.w["apply"],t)
    except (OverflowError,RecursionError) as e:
        print("unknown",key,z.maximum,z.peak,z.delta,z.last,z.phase,str(e))
if __name__=='__main__':
    for key,args in cases():trial(key,args)
