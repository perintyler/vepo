from extra378 import *
from contract325 import tree,graph322,order322,ADD,ONE,ZERO,defaultdict
def count323(V,C,t,order,reverse,w,Q):
    rank={i:k for k,i in enumerate(order)}
    idx={i:k for k,i in enumerate(order[::-1]if reverse else order)}
    f=ADD(w)
    pool=defaultdict(list)
    def add(S,z):
        pool[min(S,key=rank.get)].append((S,z))
    def clause(seq):
        z=ZERO
        for v,positive in sorted(seq,key=lambda r:-idx[r[0]]):
            z=f.mk(idx[v],z,ONE)if positive else f.mk(idx[v],ONE,z)
        add(frozenset(v for v,b in seq),z)
    for j,c in enumerate(C,1):
        if len(c)<=t:clause([(abs(i),i>0)for i in c])
        else:
            add(frozenset([-j]),f.mk(idx[-j],ONE,(-1,0)))
            for x in c:clause([(-j,False),(abs(x),x<0)])
    total=1
    for pos,v in enumerate(order):
        if v in Q:break
        w["step"]=pos
        batch=pool.pop(v,[])
        if not batch:total*=2;continue
        value=ONE;scope=set()
        for s,z in sorted(batch,key=lambda p:len(p[0])):
            value=f.apply(True,value,z)
            scope.update(s)
        scope.remove(v)
        value=f.remove(value,idx[v])
        if scope:add(frozenset(scope),value)
        else:
            assert value[1]==0
            total*=value[0]
        if len(f.nodes)>65000 or len(f.memo)>120000:f.collect(pool)
    assert pool.keys()<=Q
    answer=Counter()
    for bits in product([0,1],repeat=len(Q)):
        S=frozenset(i for i,b in zip(sorted(Q),bits)if b)
        n=total
        for batch in pool.values():
            for scope,(d,i) in batch:
                w.charge("roots",1)
                while i:
                    w.charge('hops',1)
                    j,a,b=f.nodes[i]
                    assert order[j] in Q
                    m,i=b if order[j]in S else a
                    d*=m
                n*=d
        assert n>=0
        if n:answer[S]=n
    return answer
def expected():
    raw=(Path(__file__).parent.parent/'branch379'/'main.log').read_bytes()
    assert sha256(raw).hexdigest()=='22d37ee761574aa727dd04e4ef864d01a81e97fa4fc7a08faadeeb6584e3fddf'
    return control(),{int(k):n for k,n in json.loads(raw.split(b'added ')[1]).items()}
def project(V,C,Q,T,w):
    assert Q<=V and len(Q)<=16
    out=Counter()
    def visit(row,retry=False):
        F=units(C,set(row),w)
        if F is None:return True
        if row in T:
            v=T[row]
            return all(visit(row+(x,)) for x in (v,-v) if -x not in F)
        A=V-set(map(abs,F))
        R=[tuple(x for x in c if -x not in F)for c in C if not F.intersection(c)]
        K=A&Q
        order,_=order322(graph322(A,R,3),True,w)
        O=[v for v in order if v not in K]+sorted(K)
        b=Work()
        w.charge("calls",1,30)
        try:M=count323(A,R,3,O,False,b,K)
        except OverflowError as e:M=None; print("cap",str(e),flush=True)
        for k in ['apply','nodes','remove','roots','hops','kept']:w.charge(k,b[k])
        print("leaf",row,len(K),b['apply'],b['peak'],len(M or {}),flush=True)
        if M is None:
            if retry or not K:return False
            freq=Counter(abs(x)for c in R for x in c)
            v=min(K,key=lambda i:(-freq[i],i))
            return all([visit(row+(x,),True)for x in (v,-v)])
        for S,n in M.items():out[S|frozenset(Q&F)]+=n
        return True
    ok=visit(())
    print("work",w)
    return out if ok else None
def run():
    V,C,rep,R,L=data()
    P=classify()
    a,b=rep[EARLY],rep[LATE]
    print("phases",a,b)
    T={tuple(rep[x]if x>0 else -rep[-x]for x in h):rep[i]for h,i in tree.items()}
    M=project(set(L),R,set(P)|{a,b},T,Work())
    if M is None:return
    old,new=Counter(),Counter()
    for S,n in M.items():
        assert a in S or b not in S
        code=sum(1<<j for j,i in enumerate(P)if i in S)
        (new if a in S and b not in S else old)[code]+=n
    assert (old,new)==expected()
    print("match",len(M),len(old),len(new))
if __name__=='__main__':run()
