from collections import Counter,defaultdict
from factored_query import bounded
from effect_spectrum import Budget

def put(table,k,b,n,m):
    old=table.get(k)
    if old is None or b<old[0]:table[k]=(b,bounded(n),m)
    elif b==old[0]:table[k]=(b,bounded(n+old[1]),old[2])

from powers817 import Direct
from face815 import reachable,FactoredSpectrum

def solve(z,d,weight,w):
    assert len(weight)==z.size
    k0,b0=len(z.on),sum(weight[j] for j in z.on)
    dk,db=Counter(),Counter()
    for j,s in z.signs.items():
        if s<0:k0+=1;b0+=weight[j]
        dk[abs(s)]+=1 if s>0 else -1
        db[abs(s)]+=weight[j] if s>0 else -weight[j]
    from functools import cache
    @cache
    def cost(m):
        w.charge('labels',m.bit_count())
        k=b=0
        while m:
            t=m&-m;m-=t
            j=z.names[t.bit_length()-1]
            k+=dk[j];b+=db[j]
        return k,b
    order,initial=reachable(z,z.root,w)
    e=z.root
    t=e.shift
    k,b=cost(e.bits)
    K=k+k0;B=b+b0
    radius=bounded(sum(map(abs,weight))+1)
    def dual(face):
        left,right=-radius,radius
        best=None
        def plus(a,b):
            return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
        while left<=right:
            lam=(left+right)//2
            w.charge('search',1,500)
            def move(m,j):
                i,v=cost(m)
                return (i-j if face else 0,v-lam*j,j)
            def arc(g):return plus(T[g.proof],move(g.bits,g.shift))
            w.charge('nodescan',len(order))
            T={0:(0,0,0)}
            for p in order:
                op,x,y=z.nodes[p]
                if op=='power':
                    w.charge('term',len(x))
                    v=T[0]
                    for a,h in x:v=plus(v,min(move(a,0),move(h,y)))
                    T[p]=v
                elif op=='add':T[p]=min(arc(x),arc(y))
                else:T[p]=plus(T[x.proof],T[y.proof])
            m,s,j=plus(T[e.proof],(K-t if face else 0,B-lam*t,t))
            val=s+lam*d
            if best is None or val>best[0]:
                best=val,lam,m,T
            if j==d:break
            if j<d:left=lam+1
            else:right=lam-1
        return best
    estimate,slope,negM,_=dual(True)
    lower,lam,_,T=dual(False)
    w.update(dict(estimate=estimate,faceprice=slope,kmin=d+negM,lower=lower,price=lam))
    def attempt(slack):
        offers={e.proof:slack}
        for p in reversed(order):
            if p not in offers:continue
            op,x,y=z.nodes[p]
            if op=='power':continue
            for g in (x,y):
                extra=0 if op=='mul' else T[g.proof][1]+cost(g.bits)[1]-lam*g.shift-T[p][1]
                assert extra>=0
                v=offers[p]-extra
                if v>offers.get(g.proof,-1):offers[g.proof]=v
        def prune(data,kind):
            res={}
            for i,L in data.items():
                if not L:continue
                w.charge('sort',len(L)*len(L).bit_length())
                row=res[i]=[]
                for k in sorted(L):
                    b,n,m=L[k]
                    if not row or row[-1][1]>b:
                        w.charge(kind,1,2000000)
                        if not w[kind]%16384:w.charge('memo',128)
                        row.append((k,b,n,m))
                w['width']=max(w['width'],len(row))
            return res
        tabs={0:{0:[(0,0,1,0)]}}
        uses=initial.copy()
        for p in order:
            op,x,y=z.nodes[p]
            if p in offers:
                w.charge('livepass',1)
                if not w['livepass']%128:w.charge('memo',128)
                ceiling=T[p][1]+offers[p]
                data=defaultdict(dict)
                if op=='power':
                    sub=tabs[0]
                    floor=0
                    for a,h in x:
                        data=defaultdict(dict)
                        floor+=min(cost(a)[1],cost(h)[1]-lam*y)
                        for mask,j in [(a,0),(h,y)]:
                            l,f=cost(mask)
                            for i,L in sub.items():
                                cap=lam*(i+j)+floor+offers[p]-f
                                w.charge('group',len(L))
                                for k,b,n,m in reversed(L):
                                    if b>cap:break
                                    put(data[i+j],k+l,b+f,n,m|mask)
                        sub=prune(data,'internal')
                    assert floor==T[p][1]
                    tabs[p]=sub
                elif op=='add':
                    for g in (x,y):
                        l,f=cost(g.bits)
                        for i,L in tabs.get(g.proof,{}).items():
                            j=i+g.shift
                            cap=ceiling+lam*j-f
                            w.charge('extend',len(L))
                            for k,b,n,m in reversed(L):
                                if b>cap:break
                                put(data[j],k+l,b+f,n,m|g.bits)
                    tabs[p]=prune(data,'keep')
                else:
                    A,C=tabs[x.proof],tabs[y.proof]
                    w.charge('degrees',len(A)*len(C))
                    for i,L in A.items():
                        for j,R in C.items():
                            cap=ceiling+lam*(i+j)
                            if L[-1][1]+R[-1][1]>cap:continue
                            row=data[i+j]
                            w.charge('pairs',len(L)*len(R))
                            for k,b,n,m in reversed(L):
                                if b+R[-1][1]>cap:break
                                for l,f,g,h in reversed(R):
                                    if b+f>cap:break
                                    old=row.get(k+l)
                                    if old is None or b+f<=old[0]:put(row,k+l,b+f,n*g,m|h)
                    tabs[p]=prune(data,'keep')
            if op!='power':
                for g in (x,y):
                    uses[g.proof]-=1
                    if g.proof and not uses[g.proof]:tabs.pop(g.proof,None)
        out=[]
        for k,b,n,m in tabs[e.proof].get(d-t,[]):
            r=FactoredSpectrum.expand(z,m|e.bits)
            assert k+K==len(r) and b+B==sum(weight[j] for j in r)<=lower+slack
            out.append((k+K,b+B,n,r))
        return out
    top=sum(v for v in weight if v>0)
    for step in [0,32,128,512,2048,8192]:
        cap=min(top,max(estimate,lower)+step)
        if cap<lower:return []
        w['cap']=cap
        w['tries']+=1
        out=attempt(cap-lower)
        if cap==top or out and out[0][0]==d+negM:return out
    raise OverflowError('uncertified target')
