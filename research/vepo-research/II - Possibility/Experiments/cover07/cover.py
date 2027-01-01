"""Minimum query plans for a deterministic per-(rank,line) black box."""
from functools import lru_cache
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parent.parent/'suite04'))
from suite import independent


def keys(blocks,ranks,x):
    lines=[w for i,z,o in blocks for w in (o if x>>i&1 else z)]
    return {(r,lines[r-1]) for r in ranks if r<=len(lines)}


def project(n,blocks,ranks):
    wanted=set()
    for i in range(n):
        wanted.update(keys(blocks,ranks,((1<<n)-1)^(1<<i)))
    assert len(wanted)<=20
    ids={k:1<<i for i,k in enumerate(sorted(wanted))}
    work=dict(guards=0,visits=0,peak=1,dimensions=0,probes=0)
    if not wanted:
        return ids,{},work
    a=[(0,0)]*n
    possible=[]
    for j,(bit,z,o) in enumerate(blocks):
        low=sum(min(pair) for pair in a)
        high=sum(max(pair) for pair in a)
        for b,w in enumerate((z,o)):
            work['guards']+=len(ranks)
            if w and any(low<r<=high+len(w) for r in ranks):
                possible.append((j,bit,b,w,tuple(a)))
        l,h=a[bit]
        a[bit]=l+len(z),h+len(o)
    def charge(v):
        work['visits']+=v
        if work['visits']>3000000:
            raise OverflowError('visits')

    profiles={}
    def remember(k,pair):
        if k:
            profiles[k]=min(pair,profiles.get(k,pair))
            if len(profiles)>4096:
                raise OverflowError('profiles')

    if len(ranks)==1:
        # One rank supplies at most one target. Find its cheapest mask directly.
        r=ranks[0]
        for j,owner,b,w,pre in possible:
            dp={0:(0,0)}
            for i in range(n):
                new={}
                for length,(cost,x) in dp.items():
                    for take in ((b,) if owner==i else (0,1)):
                        charge(1)
                        t=length+pre[i][take]
                        if t<r:
                            item=cost+take,x|(take<<i)
                            new[t]=min(item,new.get(t,item))
                dp=new
                work['peak']=max(work['peak'],len(dp))
            for length,item in dp.items():
                work['probes']+=1
                if r-length<=len(w):
                    remember(ids.get((r,w[r-length-1]),0),item)
        return ids,profiles,work

    basis=list(independent(dict.fromkeys(tuple(v-u for u,v in pre)
                                        for _,_,_,_,pre in possible)))
    work['dimensions']=len(basis)
    cols=[tuple(row[i] for row in basis) for i in range(n)]
    def dp(gifts):
        cur={((0,)*len(basis),0):(0,0)}
        for i,col in enumerate(cols):
            new={}
            charge(2*len(cur))
            for (shift,k),(c,x) in cur.items():
                for b in (0,1):
                    s=tuple(a+d for a,d in zip(shift,col)) if b else shift
                    state=s,k|gifts[i][b]
                    item=c+b,x|(b<<i)
                    new[state]=min(item,new.get(state,item))
            if len(new)>50000:
                raise OverflowError('cells')
            work['peak']=max(work['peak'],len(new))
            cur=new
        return cur
    shifts=dp([(0,0)]*n)
    work['shifts']=len(shifts)
    for (target,_),(_,x) in shifts.items():
        gifts=[[0,0] for _ in range(n)]
        for _,i,b,w,pre in possible:
            start=sum(pair[x>>l&1] for l,pair in enumerate(pre))
            for r in ranks:
                work['probes']+=1
                if start<r<=start+len(w):
                    gifts[i][b] |= ids.get((r,w[r-start-1]),0)
        for (s,k),item in dp(gifts).items():
            if s==target:
                remember(k,item)
    return ids,profiles,work


def solve(ids,profiles,radius):
    items=[(k,x) for k,(c,x) in profiles.items() if c<=radius]
    full=(1<<len(ids))-1
    visits=0
    @lru_cache(None)
    def exact(need):
        nonlocal visits
        if not need:
            return ()
        visits+=len(items)
        if visits>3000000 or exact.cache_info().currsize>50000:
            raise OverflowError('cover cap')
        pivot=need&-need
        best=None
        for k,x in items:
            if k&pivot:
                rest=exact(need&~k)
                if rest is not None:
                    trial=tuple(sorted(rest+(x,)))
                    if best is None or (len(trial),trial)<(len(best),best):
                        best=trial
        return best
    winner=exact(full)
    need=full
    greedy=[]
    while need:
        best=max(items,key=lambda p:((p[0]&need).bit_count(),-p[1]),default=(0,0))
        if not best[0]&need:
            greedy=None
            break
        need &= ~best[0]
        greedy.append(best[1])
    return winner,greedy,visits
