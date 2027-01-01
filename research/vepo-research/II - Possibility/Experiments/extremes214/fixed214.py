from diag214 import *
from collections import defaultdict
def zeros():return [0]*12
def muladd(w,x,y,z):
    w.charge("multiply",67)
    for i in range(11):
        if y[i]:
            for j in range(11-i):x[i+j]+=y[i]*z[j]
    x[11]+=y[11]*z[11]
def poly(k):return [comb(k,i)for i in range(11)]+[1<<k]
def add(x,c,v):
    for i,j in enumerate(v):x[i]+=c*j

def signatures(D,O,M,w):
    a=Counter()
    for i in bits(D):
        w.charge("sig",2*M.bit_count())
        a[sum(b for b in bits(M) if O[b][2]&i),sum(b for b in bits(M) if O[b][3]&i)]+=1
    return a
def distribution(sig,w):
    d={(0,0):poly(0)}
    for (p,q),k in sorted(sig.items(),key=lambda r:-(r[0][0]|r[0][1]).bit_count()):
        v=poly(k)
        v[0]=0
        v[-1]-=1
        w.charge("layers",len(d))
        nex={j:x.copy()for j,x in d.items()}
        for (a,c),mass in d.items():
            j=(a|p)&~(c|q),c|q
            if j not in nex:
                w.charge("states",1,200000)
                nex[j]=zeros()
            muladd(w,nex[j],mass,v)
        d=nex
        if len(d)>80000:raise OverflowError("layer")
    assert list(map(sum,zip(*d.values())))==poly(sum(sig.values()))
    return d

def split(D,O,U,M,w):
    left=D&(union(O[b][2]for b in bits(M^U))|union(O[b][3]for b in bits(M)))
    while True:
        right=D^left
        support={b:O[b][2]&right for b in bits(U) if O[b][2]&right}
        if len(support)<=16:return left,right,sum(support)
        def cost(b):
            m=support[b]
            w.charge("cut",len(support))
            delta=sum(1 for j,h in support.items() if m&h and h&~m and not O[j][2]&left)
            return delta,int(not O[b][2]&left),m.bit_count(),b
        left|=support[min(support,key=cost)]

def combine(O,E,D,w):
    f=cover(O,E,w)
    def price(s):
        w.charge("prices",s.bit_count())
        return sum(O[b][4]for b in bits(s))
    A=sum(b for b in O if O[b][2]&D)
    N=sum(b for b in bits(A)if not O[b][1])
    P=sum(b for b in bits(A)if O[b][1]and E[b]&N)
    U=sum(b for b in bits(P)if E[b]&N==N)
    M=N|P
    L,R,B=split(D,O,U,M,w)
    left=distribution(signatures(L,O,M,w),w)
    table=defaultdict(lambda:defaultdict(zeros))
    w["left"]=len(left)
    for (a,c),v in left.items():
        t=price(a&N)-f(a&~U)-price(a&U)
        if t>0:add(table[(a|c)&B][t],1,v)
    f.cache_clear()
    del left
    w["keys"]=len(table)
    w["thresholds"]=sum(map(len,table.values()))
    result=zeros()
    if not table:return result
    right=distribution(signatures(R,O,B,w),w)
    w['right']=len(right)
    assert all(c==0 for a,c in right)
    for mask,data in table.items():
        w.charge("sort",len(right)*len(right).bit_length()+len(data)*len(data).bit_length())
        pairs=sorted(((price(a&~mask),v)for (a,c),v in right.items()),key=lambda z:z[0])
        cnt=zeros()
        sums=zeros()
        i=0
        for t,v in sorted(data.items()):
            while i<len(pairs) and pairs[i][0]<t:
                cost,mass=pairs[i]
                add(cnt,1,mass)
                add(sums,cost,mass)
                w.charge("sum",24)
                i+=1
            muladd(w,result,v,[t*x-y for x,y in zip(cnt,sums)])
    return result

def exact(n,O,E,w):
    out=zeros()
    for _,j,p,q,c,*_ in O.values():
        if not j:
            add(out,c,poly(n-q.bit_count()))
            add(out,-c,poly(n-(p|q).bit_count()))
    D=reduce(n,O,E,w)
    w['residual']=D.bit_count()
    if D:add(out,-1,combine(O,E,D,w))
    return out

if __name__=='__main__':
    for t,n,R in graphs():
        w=Work()
        O,E=vertices(R,w)
        try:
            total=exact(n,O,E,w)
            f=cover(O,E,w)
            assert min(total)>=0
            assert total[0]==0 and total[1]==sum(f(activated(O,1<<i))for i in range(n))
            f.cache_clear()
            print("sum",t,n,*total,flush=True)
            print(t,total[1]/n,total[10]/comb(n,10),total[-1]/(1<<n))
        except OverflowError as e:print("stop",t,e)
        print(t,w,flush=True)
