from upper191 import *
class Joint(Tags):
    def __init__(self,g,a,A):
        super().__init__(a,g.q,{b:r[0] for b,r in zip(a.pred,A)},g.w)
        self.g=g
        self.always={b:r[1] for b,r in zip(a.pred,A)}
        self.C=sum(b for b in a.pred if self.always[b]!=self.E[b])
        self.contexts={}
    def feasible(self,S):
        if S in self.contexts:return self.contexts[S]
        a,g=self.a,self.g
        self.w.charge("contexts",1,100000)
        down=S|union(a.pred[b] for b in bits(S))
        up=S|union(a.succ[b] for b in bits(S))
        H=down&up
        seed=union(g.events.get((b.bit_length()-1,0,1),0) for b in bits(H))
        def covers(B):return all(self.E[b]&B for b in bits(S))
        def test(lo,hi):
            self.w.charge("nodes",1,100000)
            def probe(x):
                avoid=g.bounds(seed,dict(enumerate(vector(x,len(g.dims)))),True)
                B=self.Q&~avoid
                if covers(B):return (x,x|H,B)
            answer=probe(lo)
            if answer or lo==hi:return answer
            answer=probe(hi)
            if answer:return answer
            env={i:int(bool(lo>>i&1)) for i in a.ids if not ((lo^hi)>>i&1)}
            forced=g.bounds(seed,env,False)
            if not covers(self.Q&~forced):return None
            score=Counter()
            for j in bits(forced):
                self.w.charge('frontier',len(g.rev[j])+1)
                for p,v,L,U in g.rev[j]:
                    if p not in env and U&~forced:score[p]+=(U&~forced).bit_count()
            assert score
            b=1<<max(score,key=score.get)
            return test(lo,hi&~(b|a.succ[b])) or test(lo|b|a.pred[b],hi)
        allowed=self.Q&~union(self.always[b] for b in bits(H))
        out=test(down^H,a.universe^up) if covers(allowed) else None
        self.contexts[S]=out
        return out
    def maximum(self):
        @cache
        def rec(S):
            self.w.charge('branches',1,100000)
            if self.feasible(S) is not None:return self.count(S),S
            bad=S
            for b in bits(S):
                if self.feasible(bad^b) is None:bad^=b
            assert bad
            return max(rec(S^b) for b in bits(bad))
        try:return rec(self.C)
        finally:rec.cache_clear()
    def check(self,S,value):
        x,y,B=self.feasible(S)
        assert not x&~y and not S&~(y^x)
        assert all(not self.a.pred[b]&~m for m in (x,y) for b in bits(m))
        (D,obs,_),(other,obs2,_)=[observe182(self.g,vector(m,len(self.g.dims)),B) for m in (x,y)]
        assert obs==obs2 and D==other
        yes=sum(1<<i for i,t in enumerate(D[:-1]) if t==(1,))
        no=sum(1<<i for i,t in enumerate(D[:-1]) if t==(0,))
        fixed=yes|no|union(self.a.pred[b] for b in bits(yes))|union(self.a.succ[b] for b in bits(no))
        m=sum(b for b in self.a.pred if self.E[b]&B)&~fixed
        assert S==m and self.count(m)==value
        return x,y,B.bit_count()
def run191(args):
    for (t,f),(k,ids,A),(h,base) in zip(cases(args),kernels(),prior(),strict=True):
        w=Work()
        try:
            g,a=binary(f,w)
            assert t==k==h and ids==g.roots
            j=Joint(g,a,A)
            bound,_,_=j.best(j.always)
            assert bound>=base
            if bound>base:
                v,S=j.maximum()
                assert base<=v<=bound
                witness=j.check(S,v)
            else:
                v=base
                witness=None
            print(t,base,bound,v,witness,dict(w),flush=True)
        except OverflowError as er:print('abstain',t,er,dict(w),flush=True)
if __name__=='__main__':run191(sys.argv[1:])
