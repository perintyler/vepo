from cert219 import *

def adversary(D,H,prices,w,bias=0):
    # Find any batch of positive score, or None on proof of nonpositivity.
    w.charge('nodes',1,200000)
    w.charge('terms',len(prices)+len(H))
    H={s&D for s in H}
    if 0 in H:return None
    merged=Counter()
    for a,c in prices.items():
        p=a&D
        if not p:continue
        w.charge("force",len(H))
        if any(not h&~p for h in H):bias+=c
        else:merged[p]+=c
    if bias+sum(max(0,c)for c in merged.values())<=0:return None
    if bias+sum(merged.values())>0:return D
    penalty=min(merged,key=merged.get)
    val=merged.pop(penalty)
    assert val<0
    b=adversary(D&~penalty,H,merged,w,bias)
    if b is not None:return b
    return adversary(D,H|{penalty},merged,w,bias+val)

class Trial:
    def __init__(self,n,g,R,w):
        self.w=w
        self.R=R
        self.U=(1<<n)-1
        self.n=n
        self.B=prepare(g,[r[:4]for r in R],n,w)[0]
        self.S,self.winners,_=system(R,self.B,n,w)
        self.T=varying(R,self.B)
        self.labels=sorted({p for r in self.T for p in r[:2]if p})
        self.P={}
        for i,x in enumerate(self.B):
            for j,y in enumerate(self.B):
                if i==j:continue
                A=Counter()
                for a,b,c,z in self.T:
                    A[b if x&z else a]+=c
                    A[b if y&z else a]-=c
                self.P[i,j]={s:c for s,c in A.items()if s and c}
        pool=list(self.S)
        combos=set(pool)|{0,union(pool)}|{a|b for a,b in combinations(pool,2)}
        rng=Random(219)
        if pool:
            for _ in range(5000):combos.add(union(rng.sample(pool,rng.randrange(1,min(16,len(pool))+1))))
        self.samples={s:self.winners(s)for s in sorted(combos)}
    def code(self,m):
        self.w.charge("encode",len(self.labels))
        return sum(1<<i for i,p in enumerate(self.labels)if m&p)
    def record(self,j,m,L):
        # Reduce to one representative root for each full signature present.
        m=union(b for b in self.S.values()if b&m) if self.code(m)==self.code(union(b for b in self.S.values()if b&m)) else m
        orig=self.code(m)&L
        def ok(s):
            a=self.code(s)
            return orig==a&L and not self.winners(a)>>j&1
        assert ok(m)
        for b in bits(m):
            if ok(m^b):m^=b
        a=self.code(m)
        self.samples[a]=self.winners(a)
        return m
    def check(self,J):
        S={0}
        for a in sorted(set(k&J for k in self.S)):
            self.w.charge("cells",len(S))
            S|={m|a for m in S}
            if len(S)>50000:raise OverflowError("cells")
        allowed={m:(1<<len(self.B))-1 for m in S}
        for a,r in self.samples.items():allowed[a&J]&=r
        assert all(allowed.values())
        out={}
        trail=[]
        for z in sorted(S):
            D=self.U&~union(self.labels[b.bit_length()-1]for b in bits(J^z))
            H={self.labels[b.bit_length()-1]for b in bits(z)}
            assert self.code(D)&J==z
            for b in bits(allowed[z]):
                j=b.bit_length()-1
                for k in range(len(self.B)):
                    if k==j:continue
                    m=adversary(D,H,self.P[j,k],self.w)
                    if m is not None:
                        win=self.record(j,m,J)
                        trail.append((z,j,k,win))
                        break
                else:
                    out[z]=j
                    break
            else:
                return None,trail
        return out,trail

def run(t,n,g,R,w):
    a=Trial(n,g,R,w)
    for _ in range(100):
        pick,cl=constraints(a.samples,w)
        print('pick',t,pick,pick.bit_count(),len(a.samples),len(cl),flush=True)
        out,trail=a.check(pick)
        print("counter",t,len(trail),[(m,j,k,[b.bit_length()-1 for b in bits(z)])for m,j,k,z in trail[:3]],flush=True)
        if out is not None:
            print("solved",t,len(out),pick,w,flush=True)
            print("graph",t,json.dumps(out))
            return pick,out
    raise OverflowError('cegis')
if __name__=='__main__':
    for t,n,g,R,c in fixtures():
        if t!='513':continue
        w=Work()
        try:run(t,n,g,R,w)
        except OverflowError as e:print('stop',repr(e),w)
