from collections import Counter,defaultdict
from factored_query import bounded
from effect_spectrum import Budget

def put(table,k,b,n,m):
    old=table.get(k)
    if old is None or b<old[0]:table[k]=(b,bounded(n),m)
    elif b==old[0]:table[k]=(b,bounded(n+old[1]),old[2])

from powers817 import Direct
from face815 import reachable,FactoredSpectrum

def maximize(radius,evaluate,w):
    best=None
    L=R=None
    lam=0
    probes=0
    while True:
        val,slope,data=evaluate(lam)
        probes+=1
        if best is None or val>best[0]:best=val,lam,data
        if slope==0:break
        line=lam,slope,val-slope*lam
        if slope>0:
            L=line
            if lam==radius:break
        else:
            R=line
            if lam==-radius:break
        if not L or not R:
            lam=radius if L else -radius
            continue
        l,a,u=L;r,b,v=R
        if l+1>=r:break
        num,den=v-u,a-b
        assert l*den<=num<=r*den
        h=num//den
        upper=max(min(a*i+u,b*i+v) for i in (h,h+1))
        if upper<=best[0]:
            w['cert']+=1
            break
        if probes>=16:
            w['bisect']+=1
            lam=(l+r)//2
        else:
            lam=max(l+1,min(r-1,(2*num+den)//(2*den)))
    w['longest']=max(w['longest'],probes)
    return best

def query(z,d,bills,w,P,Q):
    weight=[P+Q*v for v in bills]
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
    def plus(a,b):
        return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
    def evaluate(lam):
        w.charge('search',1,5000)
        def move(m,j):
            i,v=cost(m)
            return (0,v-lam*j,j)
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
        m,s,j=plus(T[e.proof],(0,B-lam*t,t))
        val=s+lam*d
        return val,d-j,T
    lower,lam,T=maximize(radius,evaluate,w)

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
                    if not row or row[-1][1]-P*row[-1][0]>b-P*k:
                        w.charge(kind,1,2000000)
                        if not w[kind]%16384:w.charge('memo',128)
                        row.append((k,b,n,m))
                w.charge('resort',len(row)*len(row).bit_length())
                row.sort(key=lambda r:-r[1])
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
            out.append((k+K,(b+B-P*(k+K))//Q,n,r))
        return out
    def at(cap):
        w.charge('attempts',1)
        return sorted(attempt(cap-lower)) if cap>=lower else []
    return at,lower

def solve(z,d,bills,w):
    from math import gcd
    def endpoint(P):
        at,low=query(z,d,bills,w,P,1)
        full=sum(max(0,b+P) for b in bills)
        for step in [0,32,128,512,2048,8192,max(0,full-low)]:
            w.charge('end',1)
            rows=at(min(low+step,full))
            if rows:return rows[0 if P else -1]
            if low+step>=full:break
        return None
    first=endpoint(sum(map(abs,bills))+1)
    if first is None:return []
    last=endpoint(0)
    assert last and (first[:3]==last[:3] or first[0]<last[0] and first[1]>last[1])
    w['endpoint_pairs']=w['pairs']
    w['endpoint_scans']=w['nodescan']
    known={r[0]:r for r in [first,last]}
    stack=[(first,last)]
    while stack:
        a,b=stack.pop()
        x,y=a[:2];u,v=b[:2]
        if u-x<=1 or y-v<=1:continue
        g=gcd(y-v,u-x)
        P,Q=(y-v)//g,(u-x)//g
        w.charge('chords',1)
        at,low=query(z,d,bills,w,P,Q)
        chord=P*x+Q*y
        trials=[('chord',chord),('corner',P*(u-1)+Q*(y-1))]
        if low+128*Q<chord:trials.insert(0,('early',low+128*Q))
        for name,cap in trials:
            w.charge(name,1)
            data=at(cap)
            rows=[r for r in data if x<r[0]<u]
            if name!='early':
                assert any(r[:3]==a[:3] for r in data) and any(r[:3]==b[:3] for r in data)
            for r in rows:
                assert r[0] not in known and v<r[1]<y
                known[r[0]]=r
            if rows:
                if name!='corner':stack.extend(zip([a]+rows,rows+[b]))
                break
    return sorted(known.values())
