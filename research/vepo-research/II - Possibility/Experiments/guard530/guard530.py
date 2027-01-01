from split529 import inputs,graph
from count528 import *
from itertools import product

class Circuit:
    def __init__(self,N,w):
        self.w=w
        self.N=N
        self.gates={}
        self.memo={}
        self.rules=set()
        self.stack=[]
    def add(self,c):
        row=set(c)-{-T}
        if T in row or any(-i in row for i in row):return
        self.w.charge('clauses',1,400000)
        self.w.charge('lits',len(row),2000000)
        self.rules.add(tuple(sorted(row)))
    def either(self,L):
        s=set(L)-{-T}
        if T in s or any(-i in s for i in s):return T
        if not s:return -T
        if len(s)==1:return next(iter(s))
        key=tuple(sorted(s))
        if key not in self.memo:
            self.N+=1
            v=self.N
            assert v<T
            self.gates[v]=key
            self.memo[key]=v
            self.add((*key,-v))
            for i in key:self.add((v,-i))
        return self.memo[key]
    def fill(self,Y):
        X={**Y,T:True}
        def lit(i):return X[abs(i)]==(i>0)
        for v,row in self.gates.items():X[v]=any(map(lit,row))
        if not all(any(map(lit,r)) for r in self.rules):return None
        for v,P in reversed(self.stack):
            X[v]=any(lit(g) and not any(map(lit,c)) for c,g in P)
        X.pop(T)
        return X

def project(O,C,w,verbose=False):
    H={abs(i) for c in C for i in c}-O
    f=Circuit(max(O|H|{0}),w)
    active=defaultdict(set)
    index=defaultdict(set)
    def put(c,g):
        if g==-T:return
        w.charge('incidence',len(c)+1,2000000)
        if c not in active:
            w.charge('residual',1,400000)
            for i in c:index[i].add(c)
        if g==T:active[c]={T}
        elif T not in active[c]:active[c].add(g)
    for c in sorted(C):
        h=tuple(sorted(i for i in c if abs(i) in H))
        if not h:f.add(c)
        else:put(h,-f.either(i for i in c if abs(i) in O))
    while H:
        w.charge('rank',len(H))
        i=min(H,key=lambda v:(len(index[v])*len(index[-v]),len(index[v])+len(index[-v]),v))
        H.remove(i)
        def side(j):
            L=[]
            for c in sorted(index[j]):
                g=f.either(active.pop(c))
                for v in c:index[v].remove(c)
                L.append((tuple(t for t in c if t!=j),g))
            return L
        P,Q=side(i),side(-i)
        f.stack.append((i,P))
        w.charge('resolves',len(P)*len(Q),2000000)
        for p,a in P:
            for q,b in Q:
                w.charge('pairs',len(p)+len(q))
                s=set(p)|set(q)
                if any(-t in s for t in s):continue
                if not s:f.add((-a,-b))
                else:put(tuple(sorted(s)),-f.either([-a,-b]))
    assert not active
    return f
def probe(O,C):
    H={abs(i) for c in C for i in c}-O
    G=graph(O|H,C)
    seen=set()
    def visit(i):
        stack=[i];k=set();s=set()
        while stack:
            j=stack.pop()
            if j in seen:continue
            seen.add(j);k.add(j);s.update(G[j]&O);stack.extend(G[j]&H)
        return len(k),len(s)
    return sorted([visit(i) for i in H if i not in seen],reverse=True)[:3]
def main():
    for static in [True,False]:
        w=Work()
        O,C=inputs(static)
        print('components',probe(O,C))
        try:
            f=project(O,C,w)
            print(len(O),len(f.gates),len(f.rules),max(map(len,f.rules)))
            o,width=min_fill(graph(O|set(f.gates),f.rules),w)
            print('width',max(width))
        finally:print(dict(w))
if __name__=='__main__':main()
