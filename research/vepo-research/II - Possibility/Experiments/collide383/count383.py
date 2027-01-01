from extra378 import *
from branch379 import choose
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
    def visit(row,retry=0):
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
        w.charge("calls",1,36)
        try:M=count323(A,R,3,O,False,b,K)
        except OverflowError as e:M=None; print("cap",str(e),flush=True)
        for k in ['apply','nodes','remove','roots','hops','kept']:w.charge(k,b[k])
        print("leaf",row,len(K),b['apply'],b['peak'],len(M or {}),flush=True)
        if M is None:
            if retry==5 or not R:return False
            _,_,neg,_,_=choose(A,R,set(),w)
            return all([visit(row+(x,),retry+1)for x in (-neg,neg)])
        for S,n in M.items():out[S|frozenset(Q&F)]+=n
        return True
    ok=visit(())
    print("work",w)
    return out if ok else None

def learned(rep):
    T={tuple(rep[x]if x>0 else -rep[-x]for x in h):rep[i]for h,i in tree.items()}
    T.update({(900,-1326,-1787,-1884):1616,(-900,2109):1392,(-900,2109,1392):2170,
            (-900,2109,1392,2170):1787,(-900,-2109,2020):1399,(-900,-2109,2020,1399):1392,(-900,-2109,2020,1399,1392):837})
    return T
def masses(M,Q,a,b):
    old,new=Counter(),Counter()
    for S,n in M.items():
        assert a in S or b not in S
        code=sum(1<<j for j,i in enumerate(Q)if i in S)
        (new if a in S and b not in S else old)[code]+=n
    return old,new
def prob(X,Y):
    return sum(X.get(i,0)*n for i,n in Y.items())/(sum(X.values())*sum(Y.values()))
def run():
    V,C,rep,R,L=data()
    Q=[952,1616,1649,1787]
    a,b=rep[EARLY],rep[LATE]
    M=project(set(L),R,set(Q)|{a,b},learned(rep),Work())
    if M is None:return
    old,new=masses(M,Q,a,b)
    for X,Z in zip([old,new],expected()):
        for t in range(4):
            assert sum(n for i,n in X.items()if i&3==t)==sum(n for i,n in Z.items()if (i>>1&1)+(i>>2&2)==t)
        print('counts',json.dumps(X,sort_keys=True))
    for X in (old,new,old+new):
        print("coverage",len(X),prob(X,X),[(i,round(n/sum(X.values()),9))for i,n in X.most_common()])
    print('cross',prob(old,new))
if __name__=='__main__':run()
