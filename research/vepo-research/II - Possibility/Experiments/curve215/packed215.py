from fixed214 import *
def distribution(sig,w,B):
    d={(0,0):1}
    for (p,q),k in sorted(sig.items(),key=lambda r:-(r[0][0]|r[0][1]).bit_count()):
        v=(1+B)**k-1
        w.charge('product',k+len(d))
        nex=d.copy()
        for (a,c),mass in d.items():
            j=(a|p)&~(c|q),c|q
            if j not in nex:
                w.charge("states",1,200000)
                if len(nex)>=24000:raise OverflowError("layer")
            nex[j]=nex.get(j,0)+mass*v
        d=nex
    assert sum(d.values())==(B+1)**sum(sig.values())
    return d

def saved(O,E,D,w):
    f=cover(O,E,w)
    def price(s):
        w.charge("prices",s.bit_count())
        return sum(O[b][4]for b in bits(s))
    d=D.bit_count()
    q=d+(price(sum(O))+1).bit_length()
    w["maxbits"]=q*(d+1)
    if w["maxbits"]>40000:raise OverflowError("bits")
    radix=1<<q
    def decode(x):
        assert 0<=x and x.bit_length()<=w["maxbits"]
        return [(x>>(k*q))&(radix-1)for k in range(d+1)]
    A=sum(b for b in O if O[b][2]&D)
    N=sum(b for b in bits(A)if not O[b][1])
    P=sum(b for b in bits(A)if O[b][1]and E[b]&N)
    U=sum(b for b in bits(P)if E[b]&N==N)
    M=N|P
    L,R,B=split(D,O,U,M,w)
    left=distribution(signatures(L,O,M,w),w,radix)
    table=defaultdict(Counter)
    no_conflict=Counter()
    w["left"]=len(left)
    for (a,c),v in left.items():
        W=price(a&N)
        t=W-f(a&~U)-price(a&U)
        if t>0:
            m=(a|c)&B
            table[m][t]+=v
            if t==W:no_conflict[m]+=v
    f.cache_clear()
    del left
    result=null=0
    if table:
        right=distribution(signatures(R,O,B,w),w,radix)
        w['right']=len(right)
        assert all(c==0 for a,c in right)
        for mask,data in table.items():
            w.charge("sort",len(right)*len(right).bit_length()+len(data)*len(data).bit_length())
            pairs=sorted(((price(a&~mask),v)for (a,c),v in right.items()),key=lambda z:z[0])
            cnt=sums=i=0
            null+=no_conflict[mask]*sum(v for k,v in pairs if k==0)
            w.charge('product',1+2*len(data))
            for t,v in sorted(data.items()):
                while i<len(pairs) and pairs[i][0]<t:
                    cost,mass=pairs[i]
                    cnt+=mass
                    sums+=cost*mass
                    w.charge('product',1)
                    i+=1
                result+=v*(t*cnt-sums)
    return decode(result),decode(null)

def curves(n,O,E,w):
    costs=Counter()
    avoid=Counter({0:1})
    for _,j,p,q,c,*_ in O.values():
        if j:continue
        costs[n-q.bit_count()]+=c
        costs[n-(p|q).bit_count()]-=c
        nxt=avoid.copy()
        w.charge('avoid',2*len(avoid))
        for s,x in avoid.items():
            nxt[s|q]-=x
            nxt[s|q|p]+=x
        avoid=Counter({s:x for s,x in nxt.items() if x})
        if len(avoid)>20000:raise OverflowError("patterns")
    events=Counter({n:1})
    for s,x in avoid.items():events[n-s.bit_count()]-=x
    del avoid
    D=reduce(n,O,E,w)
    w['d']=D.bit_count()
    a,b=saved(O,E,D,w) if D else ([],[])
    def totals(row,deduct):
        w.charge("rank",(n+1)*len(row))
        return [sum(x*comb(r,k)for r,x in row.items())-(deduct[k]if k<len(deduct)else 0)for k in range(n+1)]
    v,u=totals(costs,a),totals(events,b)
    assert all(0<=u[k]<=comb(n,k) and u[k]<=v[k] and bool(u[k])==bool(v[k])for k in range(n+1))
    return v,u

if __name__=='__main__':
    ref={a[1]:list(map(int,a[3:]))for a in map(str.split,Path(__file__).parent.parent.joinpath("extremes214","fix.log").read_text().splitlines())if a[0]=='sum'}
    for t,n,R in graphs():
        w=Work()
        O,E=vertices(R,w)
        v,u=curves(n,O,E,w)
        assert v[:11]+[sum(v)]==ref[t]
        f=cover(O,E,w)
        U=(1<<n)-1
        for k in {0,1,n-1,n}:
            values=[f(activated(O,m))for m in ([0]if k==0 else [U] if k==n else [b if k==1 else U^b for b in bits(U)])]
            assert v[k]==sum(values) and u[k]==sum(bool(x)for x in values)
        f.cache_clear()
        terms=[(c,a,b)for a,b,c,*_ in R]
        ind,old,new=[polynomial(n,row)for row in [terms,[(c,a,a)for c,a,b in terms],[(c,b,b)for c,a,b in terms]]]
        assert all(a+b<=min(c,e)for a,b,c,e in zip(v,ind,old,new))
        print('graph',t,json.dumps([v,u,ind,old,new],separators=(',',':')),flush=True)
        def peak(a):
            values=[Fraction(x,comb(n,k))for k,x in enumerate(a)]
            return values.index(max(values)),float(max(values))
        print(t,n,peak(v),peak(u),float(Fraction(sum(u),1<<n)),w,flush=True)
