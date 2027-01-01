from both531 import source,check
from sub528 import data,T,Work,Counter,defaultdict
from guarded_reach import Diagram
from random import Random
from functools import cache

def derive():
    S,F,O,G,A=source()
    V,C,r,occ,arcs=data()
    dag=Diagram(max(S))
    def OR(args):
        q=0
        for a in args:q=dag.apply(q,a,True)
        return q
    @cache
    def seen(p):
        if p in r:return 1
        return OR(dag.apply(seen(q),dag.literal(g)) for q,g in arcs[p])
    return S,F,dag,{i:OR(seen(p) for p in P) for i,P in occ.items()}

def plan(S,F,d,V,w,smart):
    @cache
    def neg(q):
        if q<2:return 1-q
        i,l,h=d.nodes[q]
        return d.make(i,neg(l),neg(h))
    H={i for i in S if V[i]!=1}
    rules=defaultdict(list)
    for c in F:
        for t in c:
            if abs(t) in H:rules[t].append(tuple(i for i in c if i!=t))
    pure=set()
    live=set(H)
    steps=[]
    def safe(t):
        for row in rules[t]:
            w.charge('test',len(row))
            need=neg(V[abs(t)])
            if smart:
                for j in row:
                    if abs(j) not in live:
                        need=d.apply(need,d.literal(-j))
                    if j in pure:
                        need=d.apply(need,V[abs(j)])
            for j in row:
                if abs(j) in live and d.apply(need,neg(V[abs(j)])):return False
        return True
    while True:
        batch=[]
        for i in sorted(live):
            for t in sorted([i,-i],key=lambda t:sum(1+len(c) for c in rules[t])):
                if safe(t):
                    batch.append((t,rules[t]))
                    break
        if not batch:break
        for t,R in batch:
            live.remove(abs(t))
            if not R:pure.add(-t)
        steps.extend(batch)
        w.charge('steps',len(batch))
        w['layers']+=1
    return steps,live

def read(d,q,X):
    while q>1:
        i,a,b=d.nodes[q]
        q=b if X[i] else a
    return bool(q)
def holds(c,X):return any(X[abs(i)]==(i>0) for i in c)
def normalize(d,V,steps,X):
    Y=X.copy()
    for t,R in steps:
        if not read(d,V[abs(t)],X):
            Y[abs(t)]=any(not holds(c,Y) for c in R)==(t>0)
    return Y
def main():
    check()
    for smart in [False,True]:
        S,F,d,V=derive()
        w=Work()
        steps,live=plan(S,F,d,V,w,smart)
        print(smart,len(steps),len(live),Counter(len(r) for t,r in steps),dict(w),len(d.nodes),len(d.ops))
        print('core',sorted(live)[:36])
        for b in [False,True]:
            X=dict.fromkeys(S,b)
            Y=normalize(d,V,steps,X)
            assert all(holds(c,Y) for c in F) and normalize(d,V,steps,Y)==Y
            print('test',b,sum(Y.values()))
if __name__=='__main__':main()
