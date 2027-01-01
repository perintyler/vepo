from cover159 import *
class Grow(Cross):
    def prove(self,C,targets,opts,G):
        g=self.g
        def visit(L,D,A,B):
            self.w.charge('nodes',1,200000)
            U=[(a&(b|v[j])).bit_count() for a,b,(u,v) in zip(A,B,self.ix)]
            V=[((a|u[j])&b).bit_count() for a,b,(u,v) in zip(A,B,self.ix)]
            self.w.charge('tests',len(targets))
            if any(all(wins(U,V,z) for z in T) for T in targets):return True
            if (L|D|j)==g.U:
                self.w.charge('uncovered',1,10000)
                for q in opts:
                    x=[i for i in q if i&L]+[j]+[i for i in q if i&D]
                    x,_=sort(g,x)
                    self.w.charge('scores',sum((len(h.old)+len(h.new))*(g.n+1) for h in G))
                    F=tuple(front(G,x))
                    if all(wins(U,V,z) for z in F):
                        self.w.charge('added',1,256)
                        targets[F]=x
                        return True
                print('miss',L,D,j,U,V,flush=True)
                return False
            k=next(b for b in self.rank if not b&(L|D|j))
            return (bool(g.pred[k]&D) or visit(L|k,D,[a|u[k] for a,(u,v) in zip(A,self.ix)],B)) and (bool(g.succ[k]&L) or visit(L,D|k,A,[b|v[k] for b,(u,v) in zip(B,self.ix)]))
        for j in bits(C):
            L=C^j|g.pred[j]
            L|=unite(g.pred[b] for b in bits(L))
            if L&j:continue
            D=g.succ[j]
            if not visit(L,D,[unite(u[i] for i in bits(L)) for u,v in self.ix],[unite(v[i] for i in bits(D)) for u,v in self.ix]):return False
        return True


def grow(G,opts,w):
    H=[expand(g) for g in G]
    trial=Grow(H,None,w)
    targets={tuple(front(G,q)):q for q in opts}
    success=trial.prove(128,targets,opts,G)
    return success,targets
def run():
    for t,G,r,P,opts in instances():
        if t!='192':continue
        w=Work()
        success,targets=grow(G,opts,w)
        print(t,success,len(targets),list(compress(targets,keep,w))[:15],dict(w))
if __name__=='__main__':run()
