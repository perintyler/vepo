from count640 import *
from array import array
from functools import reduce
from operator import or_
def count(V,F,q,w,polarity=0):
    Q=q or Query()
    rows=[]; ix={}; used=[]
    def label(c):
        if c not in ix:
            w.charge('clauses',1,100000)
            w.charge('literals',len(c),1000000)
            ix[c]=len(rows)
            rows.append(c)
            used.append(sum(1<<abs(t) for t in c))
        return ix[c]
    @cache
    def support(u):
        if u<0:return 0
        i,l,h=Q.nodes[u]
        if not i:return 0
        return (1<<i)|support(l)|support(h)
    @cache
    def restrict(u,i,b):
        w.charge("cofactor",1,400000)
        if not support(u)>>i&1:return u
        k,l,h=Q.nodes[u]
        if k==i:return h if b else l
        return Q.make(k,restrict(l,i,b),restrict(h,i,b))
    memo={}
    def solve(free,R,u):
        while True:
            units=set()
            w.charge('unit',len(R))
            for j in R:
                if len(rows[j])==1:units.add(rows[j][0])
            if not units:break
            if any(-t in units for t in units):return {}
            gone=0
            for t in units:
                i=abs(t)
                gone|=1<<i
                if support(u)>>i&1:u=restrict(u,i,t>0)
            free &= ~gone
            new=set()
            for j in R:
                if not used[j]&gone:new.add(j);continue
                if not units.isdisjoint(rows[j]):continue
                row=tuple(t for t in rows[j] if -t not in units)
                if not row:return {}
                new.add(label(row))
            R=new
        S=support(u)
        allvars=S
        components=[(S,[],u)] if S else []
        w.charge('split',len(R))
        for j in R:
            t=used[j]
            allvars|=t
            row=[j]
            mark=-1
            w.charge('partition',len(components))
            for k in range(len(components)-1,-1,-1):
                mask,group,x=components[k]
                if t&mask:
                    components.pop(k)
                    if len(group)>len(row):row,group=group,row
                    row.extend(group)
                    t|=mask
                    if x!=-1:mark=x
            components.append((t,row,mark))
        assert not allvars&~free
        factor=1<<(free^allvars).bit_count()
        result={Q.nodes[u][1] if u>=0 else ():1} if not S else None
        for vs,cl,mark in sorted(components,key=lambda z:(z[2]>=0,len(z[1]))):
            value=rec(vs,sorted(cl),mark)
            if not value:return {}
            if mark<0:factor*=value[()]
            else:result=value
        return {k:n*factor for k,n in result.items()}
    def rec(vs,R,u):
        key=(array('I',R).tobytes(),u)
        if key in memo:
            w['hits']+=1
            return memo[key]
        w.charge('states',1,200000)
        w.charge('cells',len(R)+1,2000000)
        if not R:
            i=Q.nodes[u][0]
        else:
            freq=Counter()
            for j in R:
                w.charge('rank',len(rows[j]))
                score=1 if not polarity else 1<<max(0,8-len(rows[j]))
                for t in rows[j]:freq[abs(t)]+=score
            i=min(freq,key=lambda t:(-freq[t],t))
        assert vs>>i&1
        result=Counter()
        for t in [i,-i]:
            result.update(solve(vs,R+[label((t,))],u))
        w.charge('cells',len(result),2000000)
        memo[key]=result
        return result
    try:return solve(sum(1<<i for i in V),{label(c) for c in normalize(F)},Q.root if q else -1)
    finally:
        memo.clear()
        restrict.cache_clear()
        support.cache_clear()

def run():
    for p,V,F,G,D in each():
        gc.collect()
        w=Work()
        try:
            q=observed(V,F,G,D,Work())
            out=count(V,F,q,w)
            assert out and all(z and z[2]>=0 for z in out)
            print('result',*p,'joint',out)
        except (RecursionError,OverflowError) as e:print('limit',*p,str(e))
        print('work',*p,dict(w))
if __name__=='__main__':run()
