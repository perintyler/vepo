from graph213 import *
from functools import cache
from math import comb

def witnesses(n,O,E,w):
    pairs=[0]*n
    singles=0
    for b,(_,sign,p,q,*_) in O.items():
        if not sign:continue
        for j in bits(E[b]):
            r,s=O[j][2:4]
            X,Y=p&~s,r&~q
            singles|=X&Y
            w.charge("witness",X.bit_count()+Y.bit_count())
            for x in bits(X):pairs[x.bit_length()-1]|=Y
            for y in bits(Y):pairs[y.bit_length()-1]|=X
    return singles.bit_count(),sum((pairs[i]&~singles).bit_count()for i in range(n) if not singles>>i&1)//2

def cover(O,E,w):
    @cache
    def f(m):
        w.charge("states",1,200000)
        w.charge("branch",m.bit_count())
        b=max(bits(m),key=lambda j:(E[j]&m).bit_count(),default=0)
        if not b or not E[b]&m:return 0
        row=E[b]&m
        return min(O[b][4]+f(m^b),sum(O[j][4] for j in bits(row))+f(m&~(b|row)))
    return f

def activated(O,m):
    return sum(b for b,v in O.items()if v[2]&m and not v[3]&m)

def moments(n,O,E,w,f):
    sig=Counter()
    for i in range(n):
        p=sum(b for b,v in O.items()if v[2]>>i&1)
        q=sum(b for b,v in O.items()if v[3]>>i&1)
        sig[p,q]+=1
    neg=sum(b for b in O if not O[b][1])
    pos=sum(E)^neg
    def sat(P,N):
        w.charge("sat",P.bit_count()+N.bit_count())
        hi=sum(O[b][4]for b in bits(N))
        return sum(O[b][4]for b in bits(P))>=hi and f(P|N)==hi
    def key(r):
        p,q=r
        must=sum(b for b in bits(pos&p) if not O[b][3])
        return (not sat(must,neg&~q),-((p|q)&neg).bit_count(),-sum(O[b][4]for b in bits(p|q)),-sig[r])
    order=sorted(sig,key=key)
    L=len(order)
    H=[0]*(L+1)
    Q=H.copy()
    N=H.copy()
    for i in reversed(range(L)):
        p,q=order[i]
        H[i]=H[i+1]|p
        Q[i]=Q[i+1]|q
        N[i]=N[i+1]+sig[p,q]
    Z=(0,)*12
    def go(i,m,x):
        m&=x|H[i]
        w.charge("reduce",m.bit_count())
        m&=union(E[b]for b in bits(m))
        if not m:return Z
        return visit(i,m,m&x)
    @cache
    def visit(i,m,x):
        w.charge("states",1,200000)
        w.charge("arcs",m.bit_count())
        a=x&~Q[i]
        if m==a:
            v=f(m)
            return tuple(v*comb(N[i],k)for k in range(11))+(v<<N[i],)
        # Guaranteed twins can pay for every neighbour.
        cls=Counter()
        for b in bits(a):
            cls[E[b]&m]+=O[b][4]
        elim=m&neg if sat(a&pos,m&neg) else 0
        for s,c in cls.items():
            w.charge("saturate",s.bit_count())
            if c>=sum(O[b][4]for b in bits(s)):elim|=s
        if elim:
            out=list(go(i,m^elim,x))
            for b in bits(elim):
                _,_,p,q,c,*_=O[b]
                l=N[i]
                miss=0
                for j in range(i,L):
                    r,s=order[j]
                    if s&b:l-=sig[r,s]
                    elif r&b:miss+=sig[r,s]
                w.charge("fees",L-i+12)
                for k in range(11):
                    out[k]+=c*(comb(l,k)-(0 if b&x else comb(l-miss,k)))
                out[-1]+=c*((1<<l)-(0 if b&x else 1<<(l-miss)))
            return tuple(out)
        p,q=order[i]
        z=sig[p,q]
        A=go(i+1,m,x)
        B=go(i+1,m&~q,x|p)
        w.charge("conv",min(10,z)*11)
        return tuple(A[k]+sum(comb(z,j)*B[k-j]for j in range(1,min(k,z)+1))for k in range(11))+(A[-1]+((1<<z)-1)*B[-1],)
    result=go(0,sum(E),0)
    visit.cache_clear()
    return result

def control(n,R,O,E,w):
    f=cover(O,E,w)
    U=(1<<n)-1
    full=f(activated(O,U))
    whole=sum(c for a,b,c,*_ in R if a and b)
    old=sum(c for a,b,c,*_ in R if a)
    new=sum(c for a,b,c,*_ in R if b)
    print("full",whole,full,old,new,"witness",witnesses(n,O,E,w),flush=True)
    one=sum(f(activated(O,1<<i))for i in range(n))
    print("one",one,n,flush=True)
    out=moments(n,O,E,w,f)
    assert one==out[1] and out[0]==0
    f.cache_clear()
    return out

def graphs():
    for line in Path(__file__).with_name("data.log").read_text().splitlines():
        if line.startswith("graph"):
            _,t,row=line.split(" ",2)
            n,g,p,P,R=json.loads(row)
            yield t,n,R
if __name__=="__main__":
    for t,n,R in graphs():
        w=Work()
        O,E=vertices(R,w)
        print("case",t)
        try:
            out=control(n,R,O,E,w)
            print("means",t,out[1]/n,out[10]/comb(n,10),out[-1]/(1<<n),out)
        except OverflowError as exc:print("stop",repr(exc))
        print(w,flush=True)

