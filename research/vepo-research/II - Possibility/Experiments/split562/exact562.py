from fan558 import *
from bisect import bisect_left
from collections import Counter
def isolate(p,r):
    w=Work()
    pins,C=simplify_units(p.clauses,w)
    X=[c for c in C if 886 in map(abs,c)]
    F=p.chunks
    J=[j for j,(_,_,u,g,b,v) in enumerate(F) if 886 in (abs(u),abs(g))]
    print('involved',X[:10],len(X),J,len(C),dict(w))
    assert X==[(-886,2109)] and J==[484,485]
    check=simplify_units(p.clauses+[(-2109,)],w)
    print('failed',check is None)
    print('neighbor',[q for q in C if 2109 in map(abs,q)][:10])
    print('labels',[(j,row[:5],r.target[j]) for j,row in enumerate(F) if 2109 in map(abs,row[2:4])][:8])
    assert check is not None
    forced=check[0]|{TRUE}
    n=p.a.total
    charges=[]
    for i,(_,_,reach,g,b,v) in enumerate(F):
        yes=b*(n-v);no=b*v
        choose=False if -reach in forced or -g in forced else True if reach in forced and g in forced else None
        charges.append((no,yes,b,r.target[i],choose))
    print('force',len(forced),sum(t[-1] is not None for t in charges))
    margins=[]
    for t,u,d,z in r.lines:
        h,q=t.numerator,t.denominator
        w.charge('prices',len(charges))
        gap=sum(min(no*q+(b*h*n if target else 0),yes*q+(0 if target else b*h*n)) if fixed is None else (yes if fixed else no)*q+(b*h*n if target!=fixed else 0) for no,yes,b,target,fixed in charges)-u*q-d*h*n
        assert gap>0
        if not t:assert gap+u>r.lines[81][1]
        margins.append(float(Fraction(gap,n*q)))
    print('margins',min(margins),max(margins),margins[0],margins[81],sum(v>0 for v in margins))
    assert r.lines[-1][2]==0
    assert all(F[j][2]==TRUE for j in J)
    assert 886 not in map(abs,pins)
    t,u,b,z=r.lines[81]
    s,a,d,y=r.lines[80]
    mask=sum(1<<j for j in J)
    gap=d-b
    assert z^y==mask and z&mask==0 and gap==66597
    assert a-u==-t*gap*p.a.total
    L=[[],[]]
    for tau,k,h,x in r.lines:
        flag=int(bool(x&mask))
        assert (x&mask)==flag*mask
        for f in (0,1):
            row=(tau,k+(f-flag)*(a-u),h+(f-flag)*gap,(x&~mask)|(f*mask))
            if L[f] and L[f][-1][1:]==row[1:]:continue
            L[f].append(row)
    return L
def bound(L):
    dist=[-b for t,a,b,z in L]
    def f(B):
        j=bisect_left(dist,-B)
        if j>=len(L):return None
        t,a,b,z=L[j]
        if not j:return Fraction(a),a,j
        s,u,d,y=L[j-1]
        return Fraction((d-B)*a+(B-b)*u,d-b),a,j
    return f

def main():
    p,(_,r)=build()
    n=p.a.total
    L=isolate(p,r)
    if L is None:return
    F=[bound(l) for l in L]
    J=bound(r.lines)
    start=r.lines[81][2]
    end=r.lines[80][2]
    D=Counter()
    keys=Counter()
    scores=[]
    samples=[]
    for B in range(start,end+1):
        lo,hi,_=J(B)
        (a,b,i),(c,d,j)=[f(B) for f in F]
        m=min(a,c)
        h=min(b,d)
        assert lo<=m<=h<=hi
        D['zero']+=m==h
        D['tight']+=m>lo
        D['inc']+=h<hi
        D['low']+=a>d
        D['high']+=c>b
        D['tie']+=a==c
        keys[0,i]+=a<=h
        keys[1,j]+=c<=h
        scores.append([float((hi-lo)/n),float((h-m)/n),float((m-lo)/n)])
        if B in [start+820,(start+end)//2,end-100]:samples.append((B,i,j,*scores[-1],float((a-c)/n)))
    print('stats',dict(D),len(scores))
    print('summaries',[(sum(row)/len(row),max(row)) for row in zip(*scores)])
    print('keys',sum(v>0 for v in keys.values()),keys.most_common(12))
    print('samples',samples)
    print('max',max(enumerate(scores),key=lambda z:z[1][1]))
    for k,l in enumerate(L):
        w=Work()
        top=[j for (q,j),v in keys.most_common() if q==k and v][:3]
        for j in top:
            t,u,d,z=l[j]
            x=r.model(z,w)
            assert isinstance(x,dict)
            print('sample',k,j,d,float(t),l[j-1][2]-d)
if __name__=='__main__':main()
