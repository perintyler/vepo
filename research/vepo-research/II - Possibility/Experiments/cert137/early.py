from greedy import *
def shallow(t,A,b,w):
    n=b.bit_count()
    z=t.cost(A)
    delta=t.cost(A|b)-z
    w['projection']+=(len(t.old)+len(t.new))*2
    def value(x):
        w['projection']+=len(t.old)+len(t.new)
        if w['projection']>40000000:raise OverflowError('projection')
        return n*(t.cost(A|x)-z)-delta*x.bit_count()
    for x in (0,b):
        best=0
        while True:
            v,j=min((value(x^i),i) for i in bits(b))
            if v>=best:break
            x^=j
            best=v
        if x and x!=b:return x
    return None
def alternative(winner,old,w):
    memo={}
    def suggest(f,x,y,guard):
        t=residual(f,x,y)
        lighten(t)
        if guard==None:t.new.pop(t.U,None)
        seed=winner if f.old is old else winner[::-1]
        order=start(t,w)
        for _ in range(1000):
            w['projection']+=(len(order)+1)*(len(t.old)+len(t.new))
            if w['projection']>40000000:raise OverflowError('projection')
            B=envelope(t,order)
            A=0
            for b in B:
                n=b.bit_count()
                if n>=11:
                    hit=shallow(t,A,b,w)
                    if hit:
                        prior=A|hit
                        order.sort(key=lambda j:not bool(j&prior))
                        w['early']+=1
                        break
                w['probe']=max(w['probe'],n)
                if n>17:raise OverflowError(('probe',n))
                digits=list(bits(b))
                ix={d:1<<i for i,d in enumerate(digits)}
                key=Counter()
                w['projection']+=len(t.old)+len(t.new)
                for sign,bag in enumerate((t.old,t.new)):
                    for m,v in bag.items():
                        if m&b and not m&(~(A|b) if sign else A):
                            key[sum(ix[j] for j in bits(m&b)),sign]+=v
                code=n,tuple(sorted(key.items()))
                if code not in memo:
                    k=1<<n
                    w['states']+=k
                    w['ops']+=n*k
                    if w['states']>4000000 or w['ops']>40000000:raise OverflowError('state budget')
                    oldV,newV=[0]*k,[0]*k
                    for (a,side),v in key.items():
                        (oldV,newV)[side][a]=v
                    for i in bits(k-1):
                        for q in range(k):
                            if i&q:
                                oldV[q]+=oldV[q^i]
                                newV[q]+=newV[q^i]
                    inc=oldV[-1]-newV[-1]
                    memo[code]=min(range(k),key=lambda u:n*(oldV[-1]-oldV[k-1-u]-newV[u])-inc*u.bit_count())
                pick=memo[code]
                if not pick:
                    A|=b
                    continue
                prior=A|sum(d for i,d in enumerate(digits) if (pick>>i)&1)
                order.sort(key=lambda j:not bool(j&prior))
                w['repairs']+=1
                break
            else:return B
        raise OverflowError('rounds')
    return suggest
start=seed

if __name__=="__main__":evaluate(alternative)
