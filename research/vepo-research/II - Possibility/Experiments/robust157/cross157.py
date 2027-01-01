from robust157 import *
class Cross:
    def __init__(self,G,P,w):
        self.g=G[0]
        self.P=P
        self.w=w
        self.ix=[]
        for g in G:
            w.charge('index',g.n*(len(g.a)+len(g.b)))
            self.ix.append([{j:sum(1<<i for i,x in enumerate(row) if x&j) for j in bits(g.U)} for row in (g.a,g.b)])
        self.rank=sorted(bits(self.g.U),key=lambda b:-sum(r[b].bit_count() for data in self.ix for r in data))
    def prove(self,C,gap):
        g=self.g
        def visit(L,D,A,B):
            self.w.charge('nodes',1,200000)
            for side in [0,1]:
                cost=[((a if side==0 else a|u[j])&(b if side else b|v[j])).bit_count() for a,b,(u,v) in zip(A,B,self.ix)]
                d=[x-p for x,p in zip(cost,self.P)]
                if (max(d)>=gap if gap else min(d)>=0):return True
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
def choices(H):
    for h in H:
        yield cores(h)[2]
        yield max(bits(h.U),key=lambda b:min(h.cost(b),h.cost(h.U^b)))
def run():
    for t,G,r,P,opts in instances():
        gap=min(diff(G,P,q)[0] for q in opts)
        if gap and r['valid']<=150000:gap=dp(G,r,P)[0]
        H=[expand(g) for g in G]
        w=Work()
        trial=Cross(H,P,w)
        try:
            for b in reversed(range(int(gap>0),gap+1)):
                C=next((x for x in dict.fromkeys(choices(H)) if x and trial.prove(x,b)),None)
                if C:break
            print(t,gap,b if C else None,C,dict(w),flush=True)
        except OverflowError:print(t,gap,'cap',dict(w),flush=True)
if __name__=='__main__':run()
