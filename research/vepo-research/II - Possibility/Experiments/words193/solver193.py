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
        w.charge('comparisons',len(rows))
        if not any((r,d)!=(s,f) and not r&~s and not f&~d for s,f in rows):
            moves.append((r,d,rows[r,d]))
    by={b:[] for b in bits(pos|neg)}
    for r,d,i in moves:
        w.charge('index',r.bit_count())
        for b in bits(r):by[b].append((r,d,i))
    def rec(m):
        if not m&wrong:return ()
        if m in memo:return memo[m]
        w.charge('residual',1,1000000)
        if len(memo)>=199900:raise ValueError("limit")
        need=todo=(m&wrong)&-(m&wrong)
        ready={}
        while todo:
            t=todo&-todo
            todo^=t
            for r,d,i in by[t]:
                w.charge('expand',1)
                if d&m:
                    todo|=d&m&~need
                    need|=d&m
                else:
                    ready[r&m]=i
        component=need
        for r in ready:component|=r
        while True:
            old=component
            for r,d,i in moves:
                w.charge('split',1)
                if (r|d)&component:component|=(r|d)&m
            if old==component:break
        if component!=m:
            result=rec(component)+rec(m^component)
        else:
            choices=[]
            for r,i in ready.items():
                w.charge('prune',len(ready))
                if not any(r!=s and not r&~s for s in ready):
                    choices.append(rec(m^r)+(i,))
            result=min(choices,key=len)
        memo[m]=result
        return result
    return rec(pos|neg)
def replay(a,x,word):
    for i in word:
        b=1<<(abs(i)-1)
        x=x|(b|a.pred[b]) if i>0 else x&~(b|a.succ[b])
    return x
