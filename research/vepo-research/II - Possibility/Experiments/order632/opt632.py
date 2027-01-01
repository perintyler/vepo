from link632 import *
def solve(L,w):
    @cache
    def close(M):
        w.charge("close",1,200000)
        while M:
            w.charge('test',sum(len(L[i]) for i in bits(M)))
            N=union(i for i in bits(M) if any(not t&~M for t in L[i]))
            if N==M:break
            M=N
        return M
    @cache
    def search(M):
        if not M:return 0
        w.charge('states',1,200000)
        Z=M
        for i in bits(M):
            if Z&i:
                sub=close(Z^i)
                if sub:Z=sub
        return min((i|search(close(M^i)) for i in bits(Z)),key=int.bit_count)
    try:return search(close(union(L)))
    finally:
        search.cache_clear()
        close.cache_clear()
def strict(left,right,key,W,o,x,y,prog,diag,L,w):
    @cache
    def alternatives(X):
        d,v=y
        @cache
        def rec(q):
            if q==1:return 0,0,0
            w.charge("alternatives",1)
            j,s,t=d.nodes[q]
            b=o[j-1]
            choices=[]
            for f,r in enumerate([s,t]):
                if r:
                    n,I,H=rec(r)
                    choices.append((n+W[b]*(f!=bool(X&b)),I|b*f,H|b*f))
            best=min(row[0] for row in choices)
            return best,reduce(int.__and__,(i for n,i,h in choices if n==best)),union(h for n,i,h in choices if n==best)
        try:
            result=rec(v)
            Y,_=evaluate(o,X,prog)
            assert sum(W[t] for t in bits(X^Y))==result[0]
            lift(left,key,X,w)
            lift(right,key,Y,w)
            w.charge('probes',1,602)
            return result
        finally:rec.cache_clear()
    U=union(o)
    out={i:set() for i in L}
    for diff in sorted(set().union(*L.values())):
        needed=union(i for i in L if diff in L[i])
        v=Work()
        witness=blocked(diag,U^diff,v,needed)
        w.charge('cross',v['cross'])
        for i,(a,b) in witness.items():
            assert a^b==diff
            _,I,H=alternatives(a)
            _,P,Q=alternatives(b)
            if i&((I&~Q)|(P&~H)):out[i].add(diff)
    alternatives.cache_clear()
    return out
def analyze(data):
    left,right,key,W,o,x,y,prog,diag=data
    U=union(o)
    rep={i:min(j for j in key if key[j]==i) for i in o}
    M=peel(diag,U)
    L=checklinks(diag,o,key,M,False)
    for phase in ["canonical","forced"]:
        if phase=='forced':
            w=Work()
            L=strict(*data,L,w)
            print('checked',sum(map(len,L.values())),dict(w))
        w=Work()
        try:
            seen=solve(L,w)
            print("optimal",phase,seen.bit_count(),[rep[t] for t in bits(seen)],dict(w))
        except OverflowError as exc:
            print("limit",phase,exc,dict(w))
            continue
        if phase=='canonical':
            S=U^M|seen
            while S!=U:
                bad=blocked(diag,S,Work())
                add=U&~(S|bad)
                assert add
                print("emit",[rep[t] for t in bits(add)])
                S|=add
            assert not blocked(diag,U,Work())
if __name__=="__main__":analyze(findings())
