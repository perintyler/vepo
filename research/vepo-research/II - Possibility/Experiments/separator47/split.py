from collections import Counter
from alignment import _matches,_plane

def token(s,m):
    z=s|m
    return z&~(z-((s<<1)|1))

def advance(state,words,m,reverse):
    lo,hi=state
    lows=[]
    highs=[]
    for word in words:
        a,b=lo,hi
        for x in (reversed(word) if reverse else word):
            match=m.get(x,0)
            a,b=token(a,match),token(b,match)
        lows.append(a)
        highs.append(b)
    return lows[0]&lows[-1],highs[0]|highs[-1]

def certify(f,r,n):
    # r planes have first bit at rightmost target record.
    # At a strict new prefix maximum discard older viable candidates only
    # if upper sum improves. Retain the latest lower prefix record, which
    # has an upper sum no smaller than that of every preceding index.
    low=high=0
    best=at=0
    viable=0
    for j,(a,b,c,d) in enumerate(zip(_plane(f[0],n),_plane(f[1],n),
                                      _plane(r[0],n)[::-1],_plane(r[1],n)[::-1]),1):
        low+=a-d
        high+=b-c
        if high>at: viable=None
        if low>=best:
            best,at,viable=low,high,j
    return viable

class Split:
    def __init__(self):
        self.work=Counter()

    def cut(self,q,t):
        h=sum(bool(v) for v,_ in q)
        n=len(t)
        self.work['tests']+=1
        rows=4*sum(len(w) for b,words in q for w in words)
        self.work['rows']+=rows
        self.work['blocks']+=rows*((n+63)//64)
        self.work['peak']=max(self.work['peak'],(2*(h+len(set(t)))+12)*((n+7)//8))
        if self.work['rows']>2000000 or self.work['blocks']>200000000 or self.work['peak']>96*1024**2:
            raise OverflowError(self.work)
        pos=[]
        state=(0,0)
        m=_matches(t)
        for i,(bit,words) in enumerate(q):
            if bit: pos.append((i,state))
            state=advance(state,words,m,False)
        m=_matches(t[::-1])
        right={}
        state=(0,0)
        for i in reversed(range(len(q))):
            bit,words=q[i]
            state=advance(state,words,m,True)
            if bit: right[i]=state
        for k in sorted(range(1,h),key=lambda k:abs(2*k-h)):
            i,f=pos[k]
            self.work['columns']+=n+1
            if self.work['columns']>85000000: raise OverflowError(self.work)
            j=certify(f,right[i],n)
            if j is not None:
                return i,j

    def split(self,q,t,depth=0):
        h=sum(bool(b) for b,_ in q)
        self.work['depth']=max(depth,self.work['depth'])
        if h>1 and depth<20:
            found=self.cut(q,t)
            if found:
                i,j=found
                return self.split(q[:i],t[:j],depth+1)+self.split(q[i:],t[j:],depth+1)
        if h>1 and depth==20: self.work['depth_stop']+=1
        return [(q,t)]
