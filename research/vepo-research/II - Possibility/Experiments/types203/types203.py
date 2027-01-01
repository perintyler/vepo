from multi193 import bits,frontier,Work,replay
from types import SimpleNamespace
def classes(g,w):
    rows={}
    for b,r in g.pred.items():
        key=r,g.succ[b]
        rows[key]=rows.get(key,0)|b
        w.charge('index',1)
    return rows

def solve(g,rows,x,y,m,w):
    P,N=frontier(g,y,m)
    wrong=(x^y)&(P|N)
    ops=[]
    for (lo,hi),C in rows.items():
        w.charge('class',1)
        assert not (P&lo and N&hi)
        for r,good,bad,sign in ((lo,P,N,1),(hi,N,P,-1)):
            if (r&good).bit_count()<2:continue
            assert not C&good
            q=C&~bad or C&wrong or C
            j=q&-q
            ops.append((r&good,(r|j)&bad,sign*j.bit_length()))
            w.charge('macro',1)
            w.charge('original',C.bit_count())
    assert len(ops)<=len(rows)
    def fixes(t):
        return tuple(b.bit_length()*(1 if P&b else -1) for b in bits(t))
    memo={}
    def rec(t):
        if t in memo:return memo[t]
        if len(memo)>=199900:raise OverflowError()
        w.charge("states",1,1000000)
        w.charge("consider",len(ops))
        opt=fixes(wrong&t)
        for r,d,a in ops:
            if (t&r).bit_count()<2 or 1+(t&d).bit_count()>=len(opt):continue
            cand=rec(t&~(r|d))+(a,)+fixes(d&t)
            if len(cand)<len(opt):opt=cand
        memo[t]=opt
        return opt
    word=rec(P|N)
    assert not (replay(g,x,word)^y)&m
    return word

def groups(p):
    return SimpleNamespace(pred=p,succ={b:sum(j for j,m in p.items() if b&m) for b in p})
