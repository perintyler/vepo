from dense720 import *

class ADD:
    def __init__(self,seq,natural=False):
        self.level={i:j for j,i in enumerate(sorted(seq) if natural else seq)}
        self.pos={i:j for j,i in enumerate(seq)}
        self.nodes=[None,(0,1,0,1)]
        self.unique={self.nodes[1]:1}
        self.memo={}
        self.first=[len(seq)]*2
        self.w=Work()
    def intern(self,node,p):
        if node not in self.unique:
            self.w.charge("nodes",1,40000)
            self.unique[node]=len(self.nodes)
            self.nodes.append(node)
            self.first.append(p)
        return self.unique[node]
    def make(self,i,a,b):
        if a==b:return a
        fee=min(t[1] for t in (a,b) if t[0])
        p=min(self.pos[i],self.first[a[0]],self.first[b[0]])
        return self.intern((i,shift(a,-fee),shift(b,-fee)),p),fee
    def term(self,stats):
        if not stats:return EMPTY
        u,s,v,w=stats
        return self.intern((0,u,s-u*v,w),self.first[0]),v
    def value(self,edge):
        j,v=edge
        if not j:return None
        z,u,s,w=self.nodes[j]
        assert z==0
        return u,s+u*v,v,w
    def top(self,edge):
        return self.nodes[edge[0]][0] if edge[0] else 0
    def split(self,edge,i,depth=0):
        if depth>400:raise OverflowError('split depth')
        self.w.charge('split',1)
        n,f=edge
        j=self.top(edge)
        if not j or self.level[j]>self.level[i]:return edge,edge
        _,a,b=self.nodes[n]
        if i==j:return shift(a,f),shift(b,f)
        key=('restrict',n,i)
        if key not in self.memo:
            self.w.charge("memo",1,80000)
            x,y=self.split(a,i,depth+1)
            u,v=self.split(b,i,depth+1)
            self.memo[key]=self.make(j,x,u),self.make(j,y,v)
        c,d=self.memo[key]
        return shift(c,f),shift(d,f)
    def apply(self,op,a,b,depth=0):
        if depth>400:raise OverflowError('apply depth')
        self.w.charge("apply",1)
        if not (a[0] and b[0]):return EMPTY if op=='prod' else a if a[0] else b
        if op=='prod':
            if a[0]==1:return shift(b,a[1])
            if b[0]==1:return shift(a,b[1])
            delta=a[1]+b[1]
            a,b=(a[0],0),(b[0],0)
        else:
            if op=='min' and a[0]==b[0]:return min(a,b)
            delta=min(a[1],b[1])
            a,b=shift(a,-delta),shift(b,-delta)
        if a>b:a,b=b,a
        key=(op,a,b)
        if key not in self.memo:
            self.w.charge("memo",1,80000)
            i,j=self.top(a),self.top(b)
            if not i and not j:
                u,v=self.value(a),self.value(b)
                result=self.term(times(u,v) if op=='prod' else combine(u,v,op=='min'))
            else:
                k=min((t for t in (i,j) if t),key=self.level.__getitem__)
                l,h=self.split(a,k)
                x,y=self.split(b,k)
                result=self.make(k,self.apply(op,l,x,depth+1),self.apply(op,h,y,depth+1))
            self.memo[key]=result
        return shift(self.memo[key],delta)
    def clause(self,row):
        r=EMPTY
        for t in sorted(row,key=lambda j:self.level[abs(j)],reverse=True):
            r=self.make(t,r,UNIT) if t>0 else self.make(-t,UNIT,r)
        return r
    def product(self,parts):
        if EMPTY in parts:return EMPTY
        layer=sorted(f for f in parts if f!=UNIT)
        while len(layer)>1:
            layer=[self.apply("prod",layer[i],layer[i+1]) if i+1<len(layer) else layer[i] for i in range(0,len(layer),2)]
        return layer[0] if layer else UNIT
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
            parts=[self.split(edge,i) for edge in buckets[k]]
            left=shift(self.product([l for l,h in parts]),a.cost[-i])
            right=shift(self.product([h for l,h in parts]),a.cost[i])
            r=self.apply(self.phase,left,right)
            if not r[0]:return None
            assert self.first[r[0]]>k
            put(r)
        return self.value(self.product(buckets[-1]))

def run(key,args):
    a=Form(args)
    seq=order(a)[0]
    values=set()
    for natural in [False,True]:
        z=ADD(seq,natural)
        try:
            r=z.solve(a,seq)
            assert r
            print("match",int(natural),key,r,z.hidden,dict(z.w))
            values.add(r)
        except (OverflowError,RecursionError) as e:
            print("unknown",int(natural),key,z.phase,str(e),z.hidden,dict(z.w))
    assert len(values)<=1
if __name__=='__main__':
    for key,args in cases():run(key,args)
