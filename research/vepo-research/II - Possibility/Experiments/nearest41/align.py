"""Exact nearest line-choice string. Input sites have globally distinct bits."""
def matches(t):
    m={}
    for i,c in enumerate(t):
        m[c]=m.get(c,0)|(1<<i)
    return m

def pair(x,m,n):
    s=0
    for c in x:
        u=s|m.get(c,0)
        s=u&~(u-((s<<1)|1))
    return len(x)+n-2*s.bit_count()

def propagate(z,s):
    p=z|s
    return ((p+s)^p^s)>>1

def step(row,m,full):
    base,l,h=row
    z=full^l
    hi=propagate(z,m&z)
    lo=propagate(z,(m&~h)|((l^h)&(hi<<1)))
    e=lo<<1
    f=hi<<1
    return (base+1, ((l|m)&~e)|((h|m)&e&~f), (h|m)&~e),lo

def unpack(x,n):
    return format(x,'0%db'%n)[::-1][:n].encode()

def join(a,b,n):
    x,l,h=a
    y,u,v=b
    base=prev=min(x,y)
    wins=bytearray(b'0'*(n+1))
    wins[0]+=y<x
    low=bytearray(b'0'*n)
    high=low.copy()
    for i,(s,t,p,q) in enumerate(zip(*(unpack(r,n) for r in (l,h,u,v)))):
        x+=97-s-t
        y+=97-p-q
        wins[i+1]+=y<x
        best=y if y<x else x
        low[i]+=best<=prev
        high[i]+=best<prev
        prev=best
    return (base,int(low[::-1] or b'0',2),int(high[::-1] or b'0',2)),int(wins[::-1],2)

def group(f):
    paths={}
    for path,g,w in f.blocks:
        sites=paths.setdefault(path,[])
        if g>0:
            assert sites[-1][0]==1<<(g-1)
            sites[-1][1].append(w)
        else:
            sites.append((1<<(-g-1) if g else 0,[w]))
    return paths

def nearest(sites,m,n,oracle=None):
    full=(1<<n)-1
    row=(0,0,0)
    trace=[]
    for bit,words in sites:
        branches=[]
        histories=[]
        for word in words:
            r=row
            history=[]
            for c in word:
                eq=m.get(c,0)
                nxt,lo=step(r,eq,full)
                if oracle: oracle(r,eq,nxt,lo)
                history.append(lo)
                r=nxt
            branches.append(r)
            histories.append(history)
        if bit:
            row,win=join(*branches,n)
            if oracle: oracle(*branches,row,win,True)
        else:
            row,win=branches[0],0
        trace.append((bit,words,histories,win))
    j=n
    mask=0
    for bit,words,histories,win in reversed(trace):
        take=(win>>j)&1
        if take: mask|=bit
        for c,lo in zip(reversed(words[take]),reversed(histories[take])):
            if j and (lo>>(j-1))&1:
                j=(m[c]&((1<<j)-1)).bit_length()-1
                assert j>=0
    base,l,h=row
    return base+n-l.bit_count()-h.bit_count(),mask
