from shape764 import *
class Proof(Spectrum):
    def eval(self,ans):
        guaranteed=[0]
        for prod,(x,u),(y,v) in self.gates[1:]:
            a,b=guaranteed[x],guaranteed[y]
            guaranteed.append(a+b if prod else min(a,b)+int(x==y and abs(u-v)==1))
        self.arithmetic=guaranteed[ans[0]]
        return super().eval(ans)
    def solve(self,a,seq,yes=set(),no=set()):
        if a.bad or yes&no or no&a.on or not yes<=a.channels.keys()|a.on:return None
        self.strong={}
        self.conditional=set()
        self.last=()
        self.phase='setup'
        buckets=[[] for i in range(len(seq)+1)]
        def put(d,p=-1):
            self.w.charge("factors",1,2000000)
            j=min(self.first[i] for i in d)
            assert j>p
            buckets[j].append(d)
        def put_edge(e):
            i,f=e
            assert i
            put({i:(0,f)})
        put_edge((1,a.base))
        for row in sorted(map(sorted,a.rows)):put_edge(self.clause(row))
        for j,i in sorted(a.channels.items()):
            if j in yes:put_edge(self.clause([i]))
            if j in no:put_edge(self.clause([-i]))
        for p,i in enumerate(seq):
            visible=i in a.visible
            self.phase="visible" if visible else "hidden"
            parts=buckets[p]
            buckets[p]=[]
            if not parts:parts=[{1:(0,0)}]
            parts.sort(key=len,reverse=True)
            while len(parts)>1:
                self.last=p,i,len(parts),len(parts[-1]),len(parts[-2]),len(self.nodes)
                d=self.pair(parts.pop(),parts.pop())
                if not d:return None
                parts.append(d)
                self.w.charge("sort",len(parts))
                parts.sort(key=len,reverse=True)
            out={}
            self.last=p,i,len(parts[0]),len(self.nodes)
            signs=set()
            for n,v in parts[0].items():
                l,h=self.split((n,0),i)
                branches=[([l],a.cost[-i]),([h],a.cost[i])]
                if visible:
                    a0,b0=[self.merge([(edges,f)]) for edges,f in branches]
                    if a0[0] and a0[0]==b0[0] and abs(b0[1]-a0[1])==1:
                        signs.add(b0[1]-a0[1])
                    else:signs.add(0)
                    for edge in (a0,b0):self.add(out,edge,v)
                else:self.add(out,self.merge(branches),v)
            if not out:return None
            if visible and 0 not in signs:
                if len(signs)==1:self.strong[i]=signs.pop()
                else:self.conditional.add(i)
            put(out,p)
        ans=(0,0)
        for d in buckets[-1]:
            assert d.keys()=={1}
            ans=self.times(ans,d[1])
        return self.eval(ans)


def trial(key,args):
    gc.collect()
    memory()
    a=Reform(args)
    seq=biased(a,8 if key==((16,0),5) else 2)[0]
    z=Proof(seq)
    t=z.solve(a,seq)
    d,c=get(key)
    assert t=={d+j:x for j,x in enumerate(c) if x}
    linked={abs(i) for row in a.rows for i in row}
    free={i for i in a.visible-linked if abs(a.cost[i]-a.cost[-i])==1}
    assert free<=z.strong.keys()
    total,n,res,work=divide(c)
    assert len(z.strong)+len(z.conditional)<=n and z.arithmetic<=n
    print(key,'|',len(free),len(z.strong),len(z.conditional),z.arithmetic,n,sorted(z.strong.keys()-free))
    if key not in ['double','greedy',((16,0),5),((8,0),0)]:return
    selected={abs(l):(j,l) for j,l in a.channels.items()}
    yes,no=set(),set()
    for i,s in z.strong.items():
        j,l=selected[i]
        (yes if (s<0)==(l>0) else no).add(j)
    del z
    gc.collect()
    memory()
    z=Proof(seq)
    try:u=z.solve(a,seq,yes,no)
    except (OverflowError,RecursionError) as e:
        print('unknown',key,str(e))
        return
    cost=0
    for i in yes|no:
        cost+=2*len(u)
        assert cost<=2000000
        v=Counter(u)
        for j,x in u.items():v[j+1]+=x
        u=v
    assert t==u
    print("check",key,len(yes),len(no),z.w['nodes'],cost)
if __name__=='__main__':
    for key,args in cases():trial(key,args)
