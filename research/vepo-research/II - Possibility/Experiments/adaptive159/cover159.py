from envelope158 import *
class Cover(Cross):
    def prove(self,C,targets):
        g=self.g
        def visit(L,D,A,B):
            self.w.charge('nodes',1,200000)
            U=[(a&(b|v[j])).bit_count() for a,b,(u,v) in zip(A,B,self.ix)]
            V=[((a|u[j])&b).bit_count() for a,b,(u,v) in zip(A,B,self.ix)]
            self.w.charge('tests',len(targets))
            if any(all(wins(U,V,z) for z in T) for T in targets):return True
            if (L|D|j)==g.U:return False
            k=next(b for b in self.rank if not b&(L|D|j))
            return visit(L|k,D,[a|u[k] for a,(u,v) in zip(A,self.ix)],B) and visit(L,D|k,A,[b|v[k] for b,(u,v) in zip(B,self.ix)])
        for j in bits(C):
            L=C^j|g.pred[j]
            L|=unite(g.pred[b] for b in bits(L))
            if L&j:continue
            D=g.succ[j]
            if not visit(L,D,[unite(u[i] for i in bits(L)) for u,v in self.ix],[unite(v[i] for i in bits(D)) for u,v in self.ix]):return False
        return True

def trial():
    for t,G,r,P,opts in instances():
        if t not in ['604','021','192']:continue
        H=[expand(g) for g in G]
        w=Work()
        trial=Cover(H,P,w)
        cores0=list(dict.fromkeys(choices(H)))
        F=list(dict.fromkeys(tuple(front(G,q)) for q in opts))
        print(t,F,cores0,flush=True)
        try:
            for I in list(combinations(range(len(F)),2))+[tuple(range(len(F)))]:
                core=next((x for x in cores0 if x and trial.prove(x,[F[i] for i in I])),None)
                if core:break
            print(t,I,core,dict(w),flush=True)
        except OverflowError as ex:print(t,ex,dict(w))
if __name__=='__main__':trial()
