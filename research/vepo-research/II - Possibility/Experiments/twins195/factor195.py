from engine194 import *
from math import comb

class Costs(DD):
    def combine(self,H,B,mask,value,fee):
        cache={}
        last=max(self.pos[b] for b in bits(mask))
        def meet(a,b,d):
            # First value or second plus d, with first's legal domain.
            if a==1 or b==1 or self.high[a]<=d:return (0,a)
            i=min(self.var[a],self.var[b])
            if i>last and a==b:return (min(d,0),a)
            k=a,b,d
            if k not in cache:
                self.charge()
                ls=[]
                for j in range(4):
                    q=(value*2+(j&1)) if self.order[i]&mask else j
                    x,t=self.edges[a][j] if self.var[a]==i else (0,a)
                    y,u=self.edges[b][q] if self.var[b]==i else (0,b)
                    ls.append(plus(meet(t,u,d+y-x),x))
                cache[k]=self.mk(i,ls)
            return cache[k]
        return plus(meet(H[1],B[1],fee+B[0]-H[0]),H[0])

def modes(p,h):
    s=inverse(p)
    up,lo,o=orders(p,s)
    d=Costs(o)
    base=d.direct(up,lo)
    reset=[(s[b]|b,0,1) for b in bits(p[h]|h)]
    allmoves=[(m|b,i,1) for i,D in enumerate((s,p)) for b,m in D.items()]
    def closure(H,actions):
        for _ in range(len(p)+3):
            old=H
            for m,v,c in actions:H=d.combine(H,H,m,v,c)
            if old==H:return H
        raise AssertionError()
    full=closure(base,allmoves)
    out=[full]
    for free in (False,True):
        keep=closure(base,[(m,v,c-int(free and v and m==p[h]|h)) for m,v,c in allmoves if (m,v,c) not in reset])
        last=plus(base,2*len(p)+5)
        for m,v,c in reset:last=d.combine(last,keep,m,v,c)
        wipe=closure(last,allmoves)
        out.extend((keep,wipe))
    return d,out

def joint(d,roots,flag,branch):
    cur=Counter({(0,0,tuple(roots)):1})
    for i,b in enumerate(d.order):
        nexts=Counter()
        for (x,y,T),count in cur.items():
            W.charge("pairs",4)
            for j in range(4):
                seq=[]
                for k,(cost,t) in enumerate(T):
                    if d.var[t]!=i:seq.append((cost,t));continue
                    q=j&1 if branch and k==1 else j
                    seq.append(plus(d.edges[t][q],cost))
                if any(t==1 for c,t in seq):continue
                key=(int(bool(x or (b&flag and j&2))),int(bool(y or (b&flag and j&1))),tuple(seq))
                nexts[key]+=count
                if len(nexts)+len(cur)>250000:raise OverflowError("joint")
        cur=nexts
    return {(x,y,tuple(c for c,t in T)):v for (x,y,T),v in cur.items()}
def parts(p,h):
    s=inverse(p)
    iso=sum(b for b in p if not p[b]|s[b] and b!=h)
    tail=sum(p)&~(p[h]|h|iso)
    while tail:
        c=q=tail&-tail
        while q:
            b=q&-q
            q^=b
            j=(s[b]|p[b])&tail&~c
            c|=j
            q|=j
        tail^=c
        if not c&~s[h]:yield c
    yield iso
def merge(core,br,n):
    out=Counter()
    for (x,y,vals),v in core.items():
        full,a,b,c,d=vals
        for (X,Y,(k,l)),w in br.items():
            W.charge("join",1)
            if (X and not x) or (Y and not y):continue
            dist=full if not y else min((c if Y else a)+k,(d if Y else b)+l)
            out[dist]+=v*w
    return Counter({j:sum(out[j-i]*comb(n,i)*(1<<n) for i in range(n+1)) for j in range(max(out)+n+1)})

def factor(p,h):
    *branches,iso=parts(p,h)
    body=sum(p)^iso^sum(branches)
    project=lambda m:{b:p[b]&m for b in bits(m)}
    d,F=modes(project(body),h)
    core=joint(d,F,h,False)
    br={(0,0,(0,0)):1}
    metrics=[len(d.edges),d.entries]
    sub=[]
    for mask in branches:
        e,H,_,_=solve(project(mask))
        stats=joint(e,[H,H],mask,True)
        update=Counter()
        for (x,y,(k,l)),v in br.items():
            for (X,Y,(a,b)),w in stats.items():
                W.charge("multiply",1)
                update[x|X,y|Y,(k+a,l+b)]+=v*w
        br=update
        metrics[0]+=len(e.edges)
        metrics[1]+=e.entries
        sub.append((mask,e,H))
    hist=merge(core,br,iso.bit_count())
    def evaluate(x,y):
        if not y&h:r=d.evaluate(F[0],x,y)
        else:
            i=3 if y&sum(branches) else 1
            keep=d.evaluate(F[i],x,y)
            wipe=d.evaluate(F[i+1],x,y)
            for m,e,H in sub:
                keep+=e.evaluate(H,x,y)
                wipe+=e.evaluate(H,0,y)
            r=min(keep,wipe)
        return r+((x^y)&iso).bit_count()
    return hist,evaluate,[body.bit_count(),len(sub),iso.bit_count(),len(core),len(br),len(d.edges),d.entries,*metrics]
