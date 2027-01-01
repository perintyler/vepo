from live725 import *
class Fuse(ADD):
    def __init__(self,seq):
        super().__init__(seq)
        self.w=Limit()
        self.seq=seq
        self.values={}
        self.phase='init'
    def merge(self,groups,depth=0):
        if depth>400:raise OverflowError('fuse depth')
        self.w.charge('fuse',1)
        choices=[]
        for edges,cost in groups:
            self.w.charge("edge",len(edges))
            if any(not n for n,f in edges):continue
            cost+=sum(f for n,f in edges)
            ns=tuple(sorted(n for n,f in edges if n!=1))
            choices.append((cost,ns))
        if not choices:return EMPTY
        choices.sort()
        if len(choices)==2 and choices[0][1]==choices[1][1]:choices.pop()
        shift0=choices[0][0]
        if not choices[0][1]:return (1,shift0)
        if len(choices)==1 and len(choices[0][1])==1:return choices[0][1][0],shift0
        key=tuple((fee-shift0,ns) for fee,ns in choices)
        if key not in self.memo:
            self.w.charge("memo",1)
            self.w.charge("cells",sum(2+len(ns) for f,ns in key),2000000)
            p=min(self.first[n] for f,ns in key for n in ns)
            i=self.seq[p]
            sub=[[],[]]
            for f,ns in key:
                parts=[self.split((n,0),i) for n in ns]
                for j in [0,1]:sub[j].append(([t[j] for t in parts],f))
            self.memo[key]=self.make(i,self.merge(sub[0],depth+1),self.merge(sub[1],depth+1))
        return shift(self.memo[key],shift0)
    def free(self,bits):
        r=atom(0)
        for p in ids(bits):
            self.w.charge('free',1)
            i=self.seq[p]
            r=times(r,combine(atom(self.cost[-i]),atom(self.cost[i]),False))
        return r
    def count(self,edges,scope,fee,depth):
        if depth>400:raise OverflowError("count depth")
        self.w.charge('terms',len(edges))
        if any(not n for n,f in edges):return None
        fee+=sum(f for n,f in edges)
        ns=tuple(sorted(n for n,f in edges if n!=1))
        active=0
        for n in ns:active|=self.masks[n]
        assert not active&~scope
        base=times(atom(fee),self.free(scope^active))
        return times(base,self.visit(ns,active,depth)) if ns else base
    def visit(self,ns,scope,depth):
        if ns in self.values:return self.values[ns]
        self.w.charge('memo',1)
        self.w.charge('sum',1)
        self.w.charge("cells",len(ns),2000000)
        parts=[]
        for n in ns:
            reach=self.masks[n]
            g=[n]
            self.w.charge("group",len(parts))
            for j in range(len(parts)-1,-1,-1):
                s,h=parts[j]
                if s&reach:
                    g.extend(h)
                    reach|=s
                    parts.pop(j)
            parts.append((reach,g))
        if len(parts)>1:
            r=atom(0)
            for s,h in parts:
                r=times(r,self.visit(tuple(sorted(h)),s,depth+1))
                if r is None:break
        else:
            p=(scope&-scope).bit_length()-1
            i=self.seq[p]
            pairs=[self.split((n,0),i) for n in ns]
            r=None
            for j,t in enumerate((-i,i)):
                b=self.count([pair[j] for pair in pairs],scope^(1<<p),self.cost[t],depth+1)
                r=combine(r,b,False)
        self.values[ns]=r
        return r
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
        self.masks=[0,0]
        pending=[edge for bucket in buckets[len(seq)-len(a.visible):] for edge in bucket]
        needed=set()
        work=[n for n,f in pending]
        while work:
            n=work.pop()
            if n<2 or n in needed:continue
            needed.add(n)
            i,l,h=self.nodes[n]
            assert i in a.visible
            work.extend((l[0],h[0]))
        self.masks={}
        self.masks[1]=0
        for n in sorted(needed):
            i,l,h=self.nodes[n]
            self.w.charge("mask",len(a.visible))
            self.masks[n]=(1<<self.pos[i])|self.masks.get(l[0],0)|self.masks.get(h[0],0)
        self.w.charge("live",len(needed))
        return self.count(pending,sum(1<<self.pos[i] for i in a.visible),0,0)
def trial(key,args):
    gc.collect()
    memory()
    a=Reform(args)
    seq=order(a)[0]
    z=Fuse(seq)
    try:
        t=z.solve(a,seq)
        assert t
        prefix="ok "+str(key)+" "
        prev=(Path(__file__).parent.parent/'residency725/scope.log').read_text()
        for line in prev.splitlines():
            if line.startswith(prefix):
                assert t==ast.literal_eval(line[line.rindex('('):])
        print("ok",key,dict(z.w),t)
    except (OverflowError,RecursionError) as e:
        print("unknown",key,z.phase,z.last,str(e),dict(z.w))
if __name__=='__main__':
    for key,args in cases():trial(key,args)
