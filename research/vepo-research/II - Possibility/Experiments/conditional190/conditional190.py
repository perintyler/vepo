from tag189 import *
class Tags:
    def __init__(self,a,Q,E,w):
        self.a,self.Q,self.E,self.w=a,Q,E,w
        @cache
        def count(m):
            w.charge("counts",1,1000000)
            if not m:return 1
            u=0
            components=[]
            for b in bits(m):
                if b&u:continue
                seen=todo=b
                while todo:
                    j=todo&-todo
                    todo^=j
                    h=(a.pred[j]|a.succ[j])&m&~seen
                    seen|=h
                    todo|=h
                u|=seen
                components.append(seen)
            w.charge('connect',m.bit_count())
            if len(components)>1:return prod(count(s) for s in components)
            b=max(bits(m),key=lambda j:(m&(a.pred[j]|a.succ[j])).bit_count())
            return count(m&~(a.pred[b]|b))+count(m&~(a.succ[b]|b))
        self.count=count
    def best(self,K):
        E,Q,w=self.E,self.Q,self.w
        def safe(S):
            w.charge('safe',S.bit_count())
            return Q&~union(K[b] for b in bits(S))
        def miss(S):
            B=safe(S)
            return next((b for b in bits(S) if not E[b]&B),0)
        @cache
        def rec(S):
            w.charge('search',1,100000)
            j=miss(S)
            if not j:return (self.count(S),S)
            bad=S
            for b in bits(S^j):
                if not safe(bad^b)&E[j]:bad^=b
            return max(rec(S^b) for b in bits(bad))
        try:
            val,s=rec(sum(b for b in E if E[b]&~K[b]))
            B=safe(s)
            mask=sum(b for b in E if E[b]&B and not K[b]&B)
            assert mask==s
            return val,s,B
        finally:rec.cache_clear()
    def solve(self,A,g):
        E,a=self.E,self.a
        cond={b:E[b]&~A[i][1] for i,b in enumerate(a.pred)}
        signatures=[sum(b for b in E if cond[b]&r) for r in g.roots]
        upper=[self.count(s) for s in signatures]
        C=union(signatures)
        best=[1]*len(g.roots)
        prices=[]
        for x in (0,a.universe):
            env=dict(enumerate(vector(x,len(g.dims))))
            obs={b:g.bounds(g.events.get((i,0,1),0),env,True)&g.q for i,b in enumerate(a.pred)}
            # A change can be logically forced by a visible prerequisite or dependent.
            order=a.succ if x else a.pred
            K={b:obs[b]|union(obs[j] for j in bits(order[b])) for b in E}
            for i,r in enumerate(g.roots):
                m=sum(b for b in E if E[b]&r and not K[b]&r)
                assert not m&~signatures[i]
                best[i]=max(best[i],self.count(m))
            v,s,B=self.best(K)
            assert not s&~C
            prices.append((v,s.bit_count(),B.bit_count()))
        return self.count(C),prices,len(upper),sum(l==u for l,u in zip(best,upper)),sum(u>1 for u in upper),max(best),max(upper)
def run(args):
    for (t,f),(tag,ids,A) in zip(cases(args),kernels(),strict=True):
        w=Work()
        try:
            g,a=binary(f,w)
            assert t==tag and ids==g.roots
            solver=Tags(a,g.q,{b:r[0] for b,r in zip(a.pred,A)},w)
            print(t,*solver.solve(A,g),dict(w),flush=True)
        except OverflowError as er:print("abstain",t,er,dict(w),flush=True)
if __name__=='__main__':run(sys.argv[1:])
