from refine import *
def seed(t,w):
    seq=[]
    x=t.U
    while x:
        score={j:0 for j in bits(x)}
        w['projection']+=len(score)+len(t.new)+len(t.old)
        for m,v in t.old.items():
            last=m&x
            if last and not last&(last-1):score[last]-=v
        for m,v in t.new.items():
            if m&~x:continue
            w['projection']+=m.bit_count()
            for b in bits(m):score[b]+=v
        b=min(score,key=lambda j:(score[j],j))
        seq.append(b)
        x^=b
    return seq[::-1]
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
def tamper():
    f=Family(fixture=([[],[]],[1,2],2))
    f.old=Counter({1:1,2:3})
    f.new=Counter()
    f.total=4
    for masks in ([2,1],[3],[1],[1,1,2],[0,3]):
        try:Proof(Counter(),lambda *args:masks).certify(f,0,3)
        except ValueError:continue
        raise AssertionError(masks)
    assert Proof(Counter(),lambda *args:[1,2]).certify(f,0,3)==5
    print('tamper ok')
if __name__=='__main__':
    tamper()
    evaluate(alternative)
