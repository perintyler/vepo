from powers817 import Direct
from face815 import *
from math import gcd
from typing import NamedTuple

class Row(NamedTuple):
    key:int
    shift:int
    scale:int
    def moved(self,s):return Row(self.key,self.shift+s,self.scale)

class Pool:
    def __init__(self,w,mode):
        self.w=w
        self.mode=mode
        self.rows=[{0:1}]
        self.pool={((0,1),):0}
        self.cache={}
    def actual(self,r):
        return {d+r.shift:bounded(x*r.scale) for d,x in self.rows[r.key].items()}
    def get(self,r,d):
        return bounded(self.rows[r.key].get(d-r.shift,0)*r.scale)
    def save(self,t):
        w=self.w
        assert 0 in t
        w.charge('constructed',len(t),2000000)
        s=1
        if self.mode=='scale':
            w.charge('gcd',len(t))
            s=gcd(*t.values())
            if s>1:
                w.charge('divide',len(t))
                t={i:v//s for i,v in t.items()}
        if self.mode!='syntax':
            w.charge('compare',len(t)*len(t).bit_length())
            key=tuple(sorted(t.items()))
            if key in self.pool:
                w.charge('identified',1)
                return Row(self.pool[key],0,s)
            self.pool[key]=len(self.rows)
        w.charge('stored',len(t),2000000)
        self.rows.append(t)
        return Row(len(self.rows)-1,0,s)
    def product(self,a,b):
        i,j=sorted((a.key,b.key))
        k=('mul',i,j)
        if not i:
            return Row(j,a.shift+b.shift,bounded(a.scale*b.scale))
        if k not in self.cache:
            u,v=self.rows[i],self.rows[j]
            self.w.charge('pairs',len(u)*len(v))
            t=Counter()
            for d,m in u.items():
                for e,n in v.items():t[d+e]=bounded(t[d+e]+m*n)
            self.cache[k]=self.save(t)
        else:self.w.charge("hitmul",1)
        r=self.cache[k]
        return Row(r.key,a.shift+b.shift,bounded(a.scale*b.scale*r.scale))
    def plus(self,a,b):
        start=min(a.shift,b.shift)
        c=gcd(a.scale,b.scale) if self.mode=='scale' else 1
        x,y=sorted((i.key,i.shift-start,i.scale//c) for i in (a,b))
        key=('add',x,y)
        if key not in self.cache:
            t=Counter()
            for i,h,s in (x,y):
                self.w.charge("extend",len(self.rows[i]))
                for d,v in self.rows[i].items():t[d+h]=bounded(t[d+h]+s*v)
            self.cache[key]=self.save(t)
        else:self.w.charge("hitadd",1)
        r=self.cache[key]
        return Row(r.key,start,bounded(r.scale*c))
    def power(self,d,k,s):
        if not k:return Row(0,d,1)
        key=('power',k,s)
        if key not in self.cache:
            t={s*j:bounded(comb(k,j)) for j in range(k+1)} if s else {0:bounded(1<<k)}
            self.cache[key]=self.save(t)
        return self.cache[key].moved(d)

def compiled(z,w,mode,A=1,B=1):
    off,price=prices(z,w)
    order,_=reachable(z,z.root,w)
    scores={0:0};keep={};power={}
    def score(e):
        return scores[e.proof]+A*e.shift-B*price(e.bits)
    for p in order:
        op,x,y=z.nodes[p]
        if op=='power':
            shift=tied=val=0
            w.charge("group",len(x))
            for a,b in x:
                s,t=-B*price(a),A*y-B*price(b)
                shift+=int(s<t)*y
                tied+=s==t
                val+=max(s,t)
            scores[p]=val
            power[p]=(shift,tied,y)
        elif op=='add':
            top=scores[p]=max(score(x),score(y))
            keep[p]=[e for e in (x,y) if score(e)==top]
        else:
            scores[p]=scores[x.proof]+scores[y.proof]
    best=score(z.root)-B*off
    order,uses=reachable(z,z.root,w,keep)
    w['retained']=len(order)
    pool=Pool(w,mode)
    done={0:Row(0,0,1)}
    for p in order:
        op,x,y=z.nodes[p]
        if op=='power':row=pool.power(*power[p])
        elif op=='add':
            vals=[done[e.proof].moved(e.shift) for e in keep[p]]
            row=pool.plus(*vals) if len(vals)>1 else vals[0]
        else:row=pool.product(done[x.proof],done[y.proof])
        done[p]=row
    return best,scores,pool,done

def direct(z,w,mode):
    best,scores,pool,done=compiled(z,w,mode)
    return best,pool.actual(done[z.root.proof].moved(z.root.shift))

