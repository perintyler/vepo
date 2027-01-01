from sparse482 import *
import price479,ast

def possible(a,b):
    n,v,m,x=a
    i,w,f,y=b
    return i!=n and not (x^y)&m&f

def check(F,S,L):
    rows=[]
    for n,menu in S.items():
        W,req,loss=F[n]
        assert all(menu&q for q in req)
        rows.extend((n,b+1,m,x) for b,m,x,z in loss if not z&menu)
    rows.sort(key=lambda r:-r[1])
    L.charge('adj',len(rows)**2)
    adj=[sum(1<<j for j,b in enumerate(rows) if j>i and possible(a,b)) for i,a in enumerate(rows)]
    def find(p,limit):
        L.charge('clique',1,200000)
        for b in bits(p):
            i=b.bit_length()-1
            if rows[i][1]>=limit:return True
            if p&adj[i] and find(p&adj[i],limit-rows[i][1]):return True
        return False
    for k in (3,2,1):
        if find((1<<len(rows))-1,k):return k
    return 0

def dual(F,base,L):
    slack=0
    items=[]
    rng=Random(483)
    for n,(W,req,loss) in F.items():
        groups=defaultdict(list)
        for b,m,x,z in loss:groups[b,z].append((m,x))
        best=(-1,)
        for r in range(12):
            order=[(2,q) for q in req]+list(groups)
            rng.shuffle(order)
            if r%3==0:order.sort(key=lambda t:(-t[0],t[1].bit_count()))
            elif r%3==1:order.sort(key=lambda t:(t[1].bit_count(),-t[0]))
            else:order.sort(key=lambda t:t[1].bit_count())
            rem=W[:]
            val=[0]*3
            active=[]
            for b,z in order:
                L.charge('dual',z.bit_count())
                p=min(rem[k.bit_length()-1] for k in bits(z))
                if not p:continue
                for k in bits(z):rem[k.bit_length()-1]-=p
                val[b]+=p
                if b<2:active.append((p,n,b+1,z,groups[b,z]))
            key=sum(val),val[2],val[1]
            if key>best:best,choice=key,active
        assert best[0]<=base[n]
        slack+=base[n]-best[0]
        items+=choice
    return slack,items

def bound(items,L):
    bins=[]
    for p,n,b,z,cubes in sorted(items,reverse=True):
        best=None
        for j,(M,X,used,v,h) in enumerate(bins+[(0,0,set(),[0,0],0)]):
            if n in used:continue
            for m,x in cubes:
                L.charge('pack',1)
                if (X^x)&M&m:continue
                u,t=(sorted(v+[p],reverse=True)[:2],h) if b==1 else (v,max(p,h))
                cost=max(sum(u),t)-max(sum(v),h)
                k=(cost,(m&~M).bit_count(),j)
                if best is None or k<best:
                    best=k
                    group=(M|m,X|x,used|{n},u,t)
        j=best[2]
        if j==len(bins):bins.append(group)
        else:bins[j]=group
    return sum(max(sum(v),h) for M,X,used,v,h in bins),len(bins)
