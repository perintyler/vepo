from future186 import *
class Single:
    def __init__(self,g,a):
        self.g,self.a=g,a
        Symbolic.make(g)
    def find(self,node,lo,hi,desired):
        self.g.w.charge("search",1,100000)
        if lo&~hi:return None
        if node<2:return lo if node==desired else None
        p,(x,y)=self.g.d.nodes[node]
        b=1<<p
        left=self.find(x,lo,hi&~(b|self.a.succ[b]),desired)
        if left is not None:return left
        return self.find(y,lo|b|self.a.pred[b],hi,desired)
    def classify(self,bit):
        g,a=self.g,self.a
        lo=a.pred[bit]|bit
        hi=a.universe^a.succ[bit]
        seed=g.events.get((bit.bit_length()-1,0,1),0)
        low=g.bounds(seed,dict(enumerate(vector(lo,len(g.dims)))),True)&g.q
        high=g.bounds(seed,dict(enumerate(vector(hi,len(g.dims)))),True)&g.q
        env={j:int(bool(lo>>j&1)) for j in a.ids if not ((hi^lo)>>j&1)}
        upper=g.bounds(seed,env,True)&g.q
        lower=g.bounds(seed,env,False)&g.q
        groups=Counter()
        witness=None
        if upper!=lower:
            d=g.d
            active={j:1 for j in bits(seed)}
            q=deque(active)
            done={}
            while q:
                j=q.popleft()
                val=active[j]
                if val==done.get(j):continue
                done[j]=val
                g.w.charge('arcs',len(g.edges[j])+1)
                for u,h in g.edges[j]:
                    old=active.get(u,0)
                    if old==1:continue
                    p,ch=d.nodes[h]
                    cond=ch[env[p]] if p in env else h
                    new=d.op(old,d.op(val,cond,False),True)
                    if old!=new:
                        active[u]=new
                        if new==1:q.appendleft(u)
                        else:q.append(u)
            for j in bits(upper^lower):groups[active.get(j,0)]|=j
        some=every=lower
        for node,roots in groups.items():
            yes=self.find(node,lo,hi,1)
            no=self.find(node,lo,hi,0)
            assert yes is not None or no is not None
            if yes is not None:some|=roots
            if no is None:every|=roots
            if no is not None and yes is not None and witness is None:
                witness=(roots&-roots,no,yes)
        assert not (low|high)&~some and not every&~(low&high)
        return some,every,low,high,upper,lower,witness
    def run(self,t):
        g,a=self.g,self.a
        A=[self.classify(i) for i in a.pred]
        present=union(r[0] for r in A)
        unstable=union(r[0]^r[1] for r in A)
        sampled=union(r[2]^r[3] for r in A)
        missed=sum((r[0]&~(r[2]|r[3])).bit_count() for r in A)
        excess=sum((r[4]^r[0]).bit_count() for r in A)
        pivots=sum((r[0]^r[1]).bit_count() for r in A)
        if unstable:
            i=next(j for j,r in enumerate(A) if r[-1])
            root,x,y=A[i][-1]
            bit=1<<i
            def obs(z):
                assert not any(a.pred[b]&~z for b in bits(z))
                return observe182(g,vector(z,len(g.dims)),root)[1]
            def move(z):
                for b in bits(a.universe^y):z&=~(b|a.succ[b])
                for b in bits(y^bit):z|=b|a.pred[b]
                return z
            assert obs(x)==obs(x^bit) and obs(y)!=obs(y^bit)
            assert move(x)==y and move(x^bit)==y^bit
            print('proof',t,g.roots.index(root),i,x,y,flush=True)
        print('result',t,len(g.roots),present.bit_count(),unstable.bit_count(),sampled.bit_count(),pivots,missed,excess,dict(g.w),flush=True)
        print('graph',t,json.dumps([g.roots,A],separators=(',',':')),flush=True)
        return A
if __name__=='__main__':
    for t,f in cases(sys.argv[1:]):
        w=Work()
        try:Single(*binary(f,w)).run(t)
        except OverflowError as er:print('abstain',t,er,dict(w),flush=True)
