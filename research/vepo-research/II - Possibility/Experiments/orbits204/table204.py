from engine194 import W,inputs,bits,inverse
from math import comb,prod
from collections import Counter,deque
from functools import cache
from itertools import product

def types(p):
    s=inverse(p)
    rows={}
    for b in p:
        W.charge('group',1)
        key=p[b],s[b]
        rows[key]=rows.get(key,0)|b
    sets=sorted(rows.values(),key=int.bit_count)
    low={}
    for i,c in enumerate(sets):
        r=p[c&-c]
        low[1<<i]=sum(1<<j for j,m in enumerate(sets) if m&r)
    return [j.bit_count() for j in sets],low,inverse(low)

@cache
def choose(n):return [comb(n,i) for i in range(n+1)]

def frequency(n,x,y):
    # x,y=0 absent,1 mixed,2 full
    A=choose(n)
    for t in (range(1,n) if y==1 else [n if y else 0]):
        if x!=1:
            yield t,t if not x else n-t,A[t]
            continue
        for h in range(n+1):
            b=A[h]-int(h==t)-int(h==n-t)
            if b:yield t,h,A[t]*b

def statuses(ns,lo,hi):
    if len(ns)>18:raise OverflowError("types")
    out=[]
    def visit(on,off,mix):
        left=sum(lo)&~(on|off|mix)
        if not left:
            out.append(tuple(2 if on&b else int(bool(mix&b)) for b in lo))
            if len(out)>632:raise OverflowError("statuses")
            return
        b=left&-left
        visit(on,off|hi[b]|b,mix)
        visit(on|lo[b]|b,off,mix)
        if ns[b.bit_length()-1]>1:visit(on|lo[b],off|hi[b],mix|b)
    visit(0,0,0)
    return out

def scripts(ns,lo,hi,Y):
    nonempty=sum(1<<i for i,y in enumerate(Y) if y)
    notfull=sum(1<<i for i,y in enumerate(Y) if y<2)
    P=sum(b for b in bits(nonempty) if not hi[b]&nonempty)
    N=sum(b for b in bits(notfull) if not lo[b]&notfull)
    moves=[]
    for b in lo:
        for v,mask,ok,allowed in ((1,lo[b],P,not nonempty&b),(0,hi[b],N,not notfull&b)):
            if allowed and sum(ns[j.bit_length()-1] for j in bits(mask&ok))>=2:
                moves.append((b,v,mask))
    assert len(moves)<=len(ns)
    # Uniform writes and single trigger exceptions after the last uniform write.
    result={(0,0,0):0}
    todo=deque(result)
    while todo:
        pos,neg,t=todo.popleft()
        W.charge('expand',len(moves))
        for b,v,m in moves:
            key=(pos|m if v else pos&~m,neg&~m if v else neg|m,(t&~m)|b)
            if key not in result:
                result[key]=result[pos,neg,t]+1
                todo.append(key)
                if len(result)>175000:raise OverflowError("modes")
    def mode(b,pos,neg,t):
        if not (P|N)&b:return 0
        if t&b:
            if (pos|neg)&b:return 5 if (pos&N|neg&P)&b else 1
            return 2
        if pos&b:return 3
        if neg&b:return 4
        return 6
    W.charge('modes',len(result))
    return [(tuple(mode(b,*key) for b in lo),v)for key,v in result.items()]

def costs(n,t,h):
    return 0,1,max(1,h),n-t,t,n,h

def compute(p,real=False):
    ns,lo,hi=types(p)
    rows=statuses(ns,lo,hi)
    bound=sum(prod(1 if v==0 or v==2 else n-1 for n,v in zip(ns,X)) for X in rows)
    # For mixed sources and mixed targets allow h=0..n instead of n-1.
    bound=sum(prod((n+1 if x==1 else 1)*(n-1 if y==1 else 1)
              for n,x,y in zip(ns,X,Y)) for X in rows for Y in rows)
    W.charge('est',len(ns)*len(rows)**2)
    if bound>4000000:raise OverflowError('populations')
    histogram=Counter()
    modepeak=0
    for Y in rows:
        ops=scripts(ns,lo,hi,Y)
        modepeak=max(modepeak,len(ops))
        for X in rows:
            seq=[frequency(n,x,y) for n,x,y in zip(ns,X,Y)]
            for choices in product(*seq[:-1]):
                W.charge('prefix',len(ops)*len(ns))
                prefix=[costs(n,t,h) for n,(t,h,w) in zip(ns,choices)]
                mult=prod(w for t,h,w in choices)
                best={}
                for pattern,fee in ops:
                    val=fee+sum(c[j] for c,j in zip(prefix,pattern))
                    u=pattern[-1]
                    best[u]=min(val,best.get(u,val))
                for t,h,w in frequency(ns[-1],X[-1],Y[-1]):
                    a=costs(ns[-1],t,h)
                    W.charge('last',len(best))
                    histogram[min(v+a[j] for j,v in best.items())]+=mult*w
    size=sum(prod(2**n-2 for n,x in zip(ns,X) if x==1)for X in rows)
    assert histogram[0]==size and sum(histogram.values())==size**2
    return histogram,(ns,len(rows),bound,modepeak)
