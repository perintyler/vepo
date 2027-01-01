from cross157 import *
from fractions import Fraction
def dominates(U,V):
    return all(x>=y for x,y in zip(U,V))
def wins(U,V,Z):
    lo,hi=0,1
    for u,v,z in zip(U,V,Z):
        if max(u,v)<z:return False
        if min(u,v)>=z:continue
        if u>v:lo=max(lo,Fraction(z-v,u-v))
        else:hi=min(hi,Fraction(z-v,u-v))
    return lo<=hi
class Mixed(Cross):
    def prove(self,C,targets):
        g=self.g
        def visit(L,D,A,B):
            self.w.charge('nodes',1,200000)
            U=[(a&(b|v[j])).bit_count() for a,b,(u,v) in zip(A,B,self.ix)]
            V=[((a|u[j])&b).bit_count() for a,b,(u,v) in zip(A,B,self.ix)]
            self.w.charge('tests',len(targets))
            if all(wins(U,V,z) for z in targets):return True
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
def front(G,q):
    rows=set(zip(*(curve(g,q) for g in G)))
    return sorted(u for u in rows if not any(dominates(v,u) and u!=v for v in rows))
def pick(t,G,r,P,opts):
    a,q=min((diff(G,P,q)[0],q) for q in opts)
    if a and t=='126':
        a,_,q=dp(G,r,P)
    return a,q
def run():
    W=json.loads((E/'weights.json').read_bytes())
    files={t:f for t,f,_ in corpus()}
    for t,G,r,P,opts in instances():
        a,q=pick(t,G,r,P,opts)
        groups=Groups(r['paths'],r['rules'])
        f=files[t]
        for h,Wt in zip(G,[[1]*len(f.a),W[t+'-client'],W[t+'-log']]):
            A,B=[[m for m,v in zip(rr,Wt,strict=True) for _ in range(v)] for rr in (f.a,f.b)]
            groups.realize([i.bit_length()-1 for i in q],A,B,curve(h,q))
        H=[expand(g) for g in G]
        w=Work()
        trial=Mixed(H,P,w)
        cores0=list(dict.fromkeys(choices(H)))
        if t=='216':cores0+=list(bits(H[0].U))
        F=front(G,q)
        Z=[tuple(x-a for x in z) for z in F]
        try:
            core=next((x for x in cores0 if x and trial.prove(x,Z)),None)
            single=next((x for x in cores0 if x and Cross.prove(trial,x,a)),None) if a else 0
            print(t,a,F,core,single,dict(w),[j.bit_length()-1 for j in q],flush=True)
        except OverflowError:print(t,'cap',dict(w))
if __name__=='__main__':run()
