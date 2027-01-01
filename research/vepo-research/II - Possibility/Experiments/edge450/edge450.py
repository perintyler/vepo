from select449 import *
class Selector(Decision):
    def __init__(self,L,t,kind):
        super().__init__(L,kind)
        self.factor=[None]
        self.hi=[0]
        self.registry={}
        diff={x:[] for x in bits(t.optional)}
        for terms in t.roots:
            rest=t.optional
            for m,tab in terms:
                rest^=m
                for b in bits(m):
                    L.charge("marginal",len(tab)//2)
                    diff[b].extend(tab[x|b]-tab[x] for x in subsets(m^b))
            for b in bits(rest):diff[b].append(0)
        def key(b):
            v=diff[b]
            return min(v)-max(v),b
        ordered=sorted(diff,key=key if kind else None)
        self.rank={b:i for i,b in enumerate(ordered)}
        self.prices={b:sorted(v)[len(v)//2] for b,v in diff.items()}
        rows=[]
        for j,terms in enumerate(t.roots):
            a=0
            vec=[]
            rest=t.optional
            for m,tab in terms:
                rest^=m
                base,node=self.encode(sorted(bits(m),key=self.rank.get),tab,0)
                a+=base
                if node:vec.append(node)
            for b in bits(rest):
                base,node=self.encode([b],{0:0,b:0},0)
                a+=base
                if node:vec.append(node)
            rows.append((j,a,tuple(sorted(vec))))
        self.root=self.win(rows)

    def encode(self,vs,tab,x):
        if not vs:return tab[x],0
        b=vs[0]
        p,l=self.encode(vs[1:],tab,x)
        q,r=self.encode(vs[1:],tab,x|b)
        q-=self.prices[b]
        if (p,l)==(q,r):return p,l
        delta=min(p,q)
        key=b,(p-delta,l),(q-delta,r)
        if key not in self.registry:
            self.L.charge("factors",1)
            self.registry[key]=len(self.factor)
            self.factor.append(key)
            self.hi.append(max(p+self.hi[l],q+self.hi[r])-delta)
        return delta,self.registry[key]

    def win(self,rows):
        # Every residual node has minimum zero by construction.
        bound=min((a+sum(self.hi[x] for x in ids),j) for j,a,ids in rows)
        live=[r for r in rows if (r[1],r[0])<=bound]
        if len(live)==1:
            j=live[0][0]
            self.used.add(j)
            return ~j
        base=min(a for j,a,ids in live)
        common=set(live[0][2]).intersection(*(ids for j,a,ids in live[1:]))
        key=tuple((j,a-base,tuple(x for x in ids if x not in common)) for j,a,ids in live)
        if key in self.memo:return self.memo[key]
        self.L.charge("states",1,200000)
        self.L.charge("terms",sum(len(ids)+1 for j,a,ids in key),2000000)
        b=min((self.factor[x][0] for j,a,ids in key for x in ids),key=self.rank.get,default=None)
        if b is None:
            j=min((a,j) for j,a,ids in key)[1]
            self.used.add(j)
            return ~j
        outs=[]
        for z in [1,2]:
            child=[]
            for j,a,ids in key:
                after=[]
                for x in ids:
                    if self.factor[x][0]==b:
                        delta,x=self.factor[x][z]
                        a+=delta
                    if x:after.append(x)
                child.append((j,a,tuple(sorted(after))))
            outs.append(self.win(child))
        lo,hi=outs
        if lo==hi:r=lo
        else:
            spec=b,lo,hi
            if spec not in self.table:
                self.table[spec]=len(self.nodes)
                self.nodes.append(spec)
            r=self.table[spec]
        self.memo[key]=r
        return r

def main():
    (a,_),(b,B)=acquire(sys.argv[1])
    W=Work()
    data=[Dictionary(n,a[n],b[n],B[n],W) for n in sorted(a.keys()|b.keys())]
    print("work",dict(W),flush=True)
    for kind in [1,0]:
        L=Work()
        rng=Random(450)
        stats=[]
        try:
            for t in data:
                D=Selector(L,t,kind)
                for d in [t.old,t.new]+[t.fixed|(t.optional&rng.getrandbits(t.optional.bit_length())) for _ in range(80)]:
                    if d:
                        L.charge("sample",sum(map(len,t.roots)))
                        assert D.get(D.root,d)[0]==t.choose(d)[1]
                entries=sum(1<<(t.optional&b).bit_count() for j in D.used for b in t.columns[j].values() if b&(t.optional|t.fixed))
                row=t.n,len(D.used),len(D.nodes),D.height(D.root),entries
                stats.append(row)
                if row[2]>100:print("large",row,flush=True)
            print("done",kind,list(map(sum,zip(*stats))),list(map(max,zip(*stats))),dict(L))
        except OverflowError as e:print("cap",kind,t.n,e,dict(L),flush=True)
if __name__=="__main__":main()
