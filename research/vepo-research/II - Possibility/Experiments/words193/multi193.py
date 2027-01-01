from products import bits
from atomic_groups import union
from order_blocks import Work
def frontier(a,y,m):
    pos=m&y
    neg=m&~y
    return (sum(b for b in bits(pos) if not a.succ[b]&pos),
            sum(b for b in bits(neg) if not a.pred[b]&neg))

def solve(a,x,y,m,w,safe=False):
    pos,neg=frontier(a,y,m)
    wrong=(x^y)&(pos|neg)
    memo={}
    rows={}
    for b in a.pred:
        for act,r,good,bad in ((b.bit_length(),b|a.pred[b],pos,neg),
                             (-b.bit_length(),b|a.succ[b],neg,pos)):
            w.charge('build',1)
            if r&good and not (safe and r&bad):
                rows.setdefault((r&good,r&bad),act)
    moves=[]
    for r,d in rows:
        if r.bit_count()<2:continue
        w.charge('multicomp',len(rows))
        if not any((r,d)!=(s,f) and not r&~s and not f&~d for s,f in rows):
            moves.append((r,d,rows[r,d]))
    def fix(m):
        return tuple(b.bit_length()*(1 if b&pos else -1) for b in bits(m))
    def rec(m):
        if m in memo:return memo[m]
        w.charge('residual',1,280000)
        if len(memo)>=199900:raise ValueError("limit")
        best=fix(m&wrong)
        w.charge('multi',len(moves))
        for r,d,i in moves:
            if 1+(d&m).bit_count()>=len(best) or (r&m).bit_count()<2:continue
            cand=rec(m&~(r|d))+(i,)+fix(m&d)
            if len(cand)<len(best):best=cand
        memo[m]=best
        return best
    return rec(pos|neg)
def replay(a,x,word):
    for i in word:
        b=1<<(abs(i)-1)
        x=x|(b|a.pred[b]) if i>0 else x&~(b|a.succ[b])
    return x
