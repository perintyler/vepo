from ideal185 import *
class Future(Legal):
    def exclude(self,D):
        if not hasattr(self,'by'):self.by=defaultdict(list)
        super().exclude(D)
        self.by[self.event].append(self.clauses[-1])
    def pick(self,node):
        out=0
        assert node
        while node>1:
            p,(a,b)=self.d.nodes[node]
            if not a:out|=1<<p
            node=a or b
        return out
    def protocols(self):
        a=self.a
        d=self.d
        op=d.op
        @cache
        def flip(node):
            if node<2:return 1-node
            p,k=d.nodes[node]
            return d.make(p,tuple(map(flip,k)))
        @cache
        def spread(node,up):
            if node<2:return node
            p,(lo,hi)=d.nodes[node]
            x=spread(lo,up)
            y=spread(hi,up)
            both=op(x,y,True)
            return d.make(p,(x,both) if up else (both,y))
        modes=[self.legal]*4
        records={}
        important=0
        for bit in a.pred:
            clauses=getattr(self,'by',{}).get(bit,[])
            if not clauses:
                important|=bit
                continue
            guard=self.cube(bit,a.succ[bit])
            edge=op(self.legal,guard,False)
            visible=edge
            for pred in clauses:visible=op(visible,pred,False)
            if visible:important|=bit
            types=[visible,spread(visible,False),spread(visible,True),int(bool(visible))]
            for i,F in enumerate(types):
                req=op(flip(guard),F,True)
                modes[i]=op(modes[i],req,False)
                if i and i not in records:
                    diff=op(op(edge,flip(visible),False),F,False)
                    if not diff:continue
                    x=self.pick(diff)
                    guard2=[None,self.cube(x,0),self.cube(0,a.universe^x),1][i]
                    y=self.pick(op(visible,guard2,False))
                    reset=(a.universe^y) if i!=1 else 0
                    add=(y^bit) if i!=2 else 0
                    def answer(u):return direct(self.g,vector(u,len(self.g.dims)))
                    def move(u):
                        for j in bits(reset):u&=~(j|a.succ[j])
                        for j in bits(add):u|=j|a.pred[j]
                        return u
                    assert answer(x)==answer(x^bit)
                    assert move(x)==y and move(x^bit)==y^bit
                    assert answer(y)!=answer(y^bit)
                    records[i]=(bit,x,y)
        assert modes[0]==self.root
        counts=[self.count(m,0) for m in modes]
        assert all((counts[i]>counts[0])==(i in records) for i in (1,2,3))
        # Independent count on visible subposet, constrain remaining variables to zero.
        sub=self.cube(0,a.universe^important)
        for j in bits(important):
            for b in bits(a.pred[j]&important):
                sub=op(sub,self.cube(j,b,False),False)
        assert self.count(sub,0)==counts[3]
        return counts,records,important
def explicit(z):
    g=z.g
    a=z.a
    states=[number(z.use(z.legal).select(i)) for i in range(z.states)]
    assert len(set(states))==z.states
    signatures={}
    labels=[]
    for m in states:
        out=direct(g,vector(m,len(g.dims)))
        key=tuple(sorted((j,tuple(r.items())) for j,r in out.items()))
        labels.append(signatures.setdefault(key,len(signatures)))
    ids={m:i for i,m in enumerate(states)}
    results=[len(signatures)]
    for mode in (1,2,3):
        edges=[[ids[x|b|a.pred[b]] for b in a.pred if mode&1]+[ids[x&~(b|a.succ[b])] for b in a.succ if mode&2] for x in states]
        arr=labels
        while True:
            g.w.charge('refinement',len(edges)*max(1,len(edges[0])))
            keys={}
            nxt=[]
            for i,row in enumerate(edges):
                key=arr[i],tuple(arr[k] for k in row)
                nxt.append(keys.setdefault(key,len(keys)))
            if nxt==arr:break
            arr=nxt
        results.append(len(keys))
    return results
def real(t,g,a):
    z=Future(g,a)
    counts,proof,b=z.protocols()
    if z.states<=2500:assert explicit(z)==counts
    print(t,len(a.ids),b.bit_count(),z.states,*counts,json.dumps(proof,separators=(',',':')),dict(g.w),flush=True)
if __name__=='__main__':
    for t,f in cases(sys.argv[1:]):
        w=Work()
        try:real(t,*binary(f,w))
        except OverflowError as er:print('abstain',t,er,dict(w),flush=True)
