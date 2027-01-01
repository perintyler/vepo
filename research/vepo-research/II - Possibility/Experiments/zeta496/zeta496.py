from residual495 import *
from spelling_roots import polynomial

def audit(cache,origin):
    W,A=Work(),Work()
    names,data0,fixed,C,ts=lazydata(cache,W)
    P=[]
    for n,t in ts.items():
        M=make(t,C,W)
        for j in select(M,A):
            terms=[(m,{x:r[x^(origin&m)] for x in r}) for m,r in M.roots[j]]
            P.append(polynomial(terms,W))
    return P,dict(W)

def transform(table,scope,sign,L):
    for b in bits(scope):
        L.charge('zeta',len(table)//2)
        for x in subsets(scope^b):table[x|b]+=sign*table[x]

def add(P,r):
    for m,v in r.items():
        if not v:continue
        P[m]=P.get(m,0)+v
        if P[m]==0:del P[m]

class Layout(Reduced):
    def optimize(self,C,detail=False):
        L=self.L
        origin=0
        for depth in range(5):
            while True:
                residual=C.copy()
                residual.pop(1,None)
                if not residual:return C.get(1,0),origin
                m,x,_=self.choose(residual)
                if not m:m,x=self.stronger(residual,depth)
                if not m:break
                C=self.fix(C,m,x)
                origin|=x
        F={}
        for q,w in C.items():
            scope=reduce(or_,self.influence(q))
            L.charge('local',1<<scope.bit_count(),400000)
            row={x:w*self.truth(q,x) for x in subsets(scope)}
            transform(row,scope,-1,L)
            add(F,row)
        if detail:print('residual',len(C),len(F),len(self.rows),flush=True)
        history=[]
        while True:
            adj=Counter()
            for m in F:
                L.charge('order',m.bit_count())
                for k in bits(m):adj[k]|=m
            if not adj:break
            k=min(adj,key=lambda b:(adj[b].bit_count(),b))
            scope=adj[k]^k
            L['bag']=max(L['bag'],scope.bit_count()+1)
            L.charge('rows',1<<scope.bit_count(),400000)
            row={x:F.pop(x|k,0) for x in subsets(scope)}
            transform(row,scope,1,L)
            use={x for x,v in row.items() if v<0}
            history.append((k,scope,use))
            for x in row:row[x]=min(0,row[x])
            transform(row,scope,-1,L)
            add(F,row)
            if detail:print('step',k.bit_length()-1,scope.bit_count(),len(use),len(F),L['rows'],flush=True)
        for k,s,use in reversed(history):
            if origin&s in use:origin|=k
        return F.get(0,0),origin

def main():
    W,A,L=Work(),Work(),Work()
    P=scores(sys.argv[1],W,A)
    origin=611001561649754259943607527477834775100791199
    d=Layout(L)
    try:
        C=d.fees(convert(P,origin,L))
        z,x=d.optimize(C,True)
        assert z==d.value(C,x)
        Q=convert(P,x^origin,L)
        v=measure(Q,L)
        assert v[0]==z
        print('optimum',v,x^origin,flush=True)
        check,work=audit(sys.argv[1],x^origin)
        assert Q==check
        print('witness',len(Q),work)
    except OverflowError as e:print('cap',str(e))
    finally:print(dict(L))
if __name__=='__main__':main()
