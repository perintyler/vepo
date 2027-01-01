from sequence417 import *
from bisect import bisect_right

def flood(z,g):
    z&=g
    d=1
    while d<g.bit_length():
        z|=(z<<d)&g
        g&=g<<d
        d*=2
    return z

def inverse(a):
    pairs=sorted((v,1<<j) for j,v in enumerate(a))
    m=[0]
    for _,x in pairs:
        m.append(m[-1]|x)
    return [v for v,x in pairs],m

def solve(cost,full,best,out,h,L):
    n=full.bit_count()
    assert len(out)+n==len(best)
    tables=[inverse([v-best[i+j] for j,v in enumerate(out)]) for i in range(n+1)]
    def test(lim):
        D={}
        for s,v in cost.items():
            a,m=tables[s.bit_count()]
            allowed=m[bisect_right(a,lim-v)]
            seed=int(s==0)
            L.add("edges",s.bit_count())
            if allowed:
                for x in onebits(s):
                    seed|=D[s^x]
            D[s]=flood(seed,allowed) if seed else 0
        j=len(out)-1
        if not D[full]>>j:
            return None
        s=full
        moves=[]
        while s or j:
            if j and D[s]>>(j-1)&1:
                j-=1
                moves.append(0)
            else:
                x=next(x for x in onebits(s) if D[s^x]>>j&1)
                moves.append(x)
                s^=x
        return moves[::-1]
    lo=-1
    assert test(h)!=None
    while h>lo+1:
        mid=(lo+h)//2
        if test(mid)!=None:h=mid
        else:lo=mid
    seq=test(h)
    s=j=0
    scores=[0]
    for i,x in enumerate(seq,1):
        s^=x
        if not x:j+=1
        scores.append(cost[s]+out[j]-best[i])
    assert max(scores)==h and min(scores)==0 and s==full and j+1==len(out)
    return h,seq,scores

def split_order(ts,best,out,order,i,L):
    t,old=ts[i]
    L.add("terms",sum(map(len,t.costs))<<t.opt.bit_count())
    cost={s:t.choose(s^old)[0] for s in masks(t.opt)}
    rest=[move for move in order if move[0]!=i]
    actual=[z-cost[0] for z in sequence(rest,ts)]
    hp=max(x-y for x,y in zip(sequence(order,ts),best))
    for label,v in [("lower",out[i]),("upper",actual)]:
        h,seq,scores=solve(cost,t.opt,best,v,hp,L)
        loc=[(j,t.keys[x.bit_length()-1].decode(),scores[j]) for j,x in enumerate(seq,1) if x]
        print(label,h,scores.index(h),loc)
    it=iter(rest)
    ans=[(i,x) if x else next(it) for x in seq]
    assert scores==[x-y for x,y in zip(sequence(ans,ts),best)]
    return ans
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    L=Lim()
    best,out=outside(curves,L)
    order=saved(ts)
    i=next(i for i,(t,_) in enumerate(ts) if t.k==5)
    new=split_order(ts,best,out,order,i,L)
    print("work",dict(L))
    print("order",json.dumps([ts[i][0].keys[b.bit_length()-1].decode() for i,b in new]))
