from donor_response import Problem,Response,encode,bits,Work,labels,fingerprint,TRUE,satisfies,digest
from screened_median import ScreenedMedians
import screened_median
from freq541 import frequencies
from preference_cores import simplify_units,soft
from overlap_cover import refine,extensions
from ordinal_diagram import address
from fractions import Fraction
from pathlib import Path
import json

def build():
    N,_,_,F=frequencies()
    assert digest(F)=='e2570a5fbb646117dc5564baa8999167fcf6cb439d596e1bc2cd459ded8b0e47'
    screened_median.frequencies=lambda a:(F,Work())
    p=Problem()
    assert p.a.total==N
    R=[]
    for side,f in [('old','pure'),('new','new')]:
        log=Path(__file__).parent.parent/'both553'/(f+'.log')
        L=next(json.loads(s[5:])[0] for s in log.read_text().splitlines() if s.startswith('json '))
        r=Response(p,side,encode([z for t,a,b,z in L]))
        R.append(r)
    return p,R

def axis(p,R):
    n=p.a.total
    F=p.chunks
    common=sum(1<<j for j,(x,y) in enumerate(zip(*[r.target for r in R])) if x==y)
    weight=lambda z:sum(F[i][4] for i in bits(z))
    L=sum(row[4] for row in F)-weight(common)
    print('common',common.bit_count(),weight(common),'distance',L)
    w=Work()
    pins,residual=simplify_units(p.clauses,w)
    fixed={abs(i):i>0 for i in pins}|{TRUE:True}
    unknown=[]
    for i in bits(common):
        _,_,r,g,b,v=F[i]
        want=R[0].target[i]
        if not any(t!=-TRUE and fixed.get(abs(t))!=(t>0) and abs(t) in fixed for t in (r,g)) and any(abs(t) not in fixed for t in (r,g)):
            unknown.append(i)
    print('unit open',len(unknown),'varying by votes',sum(0<F[i][-1]<n for i in bits(common)))
    M=ScreenedMedians(p)
    print('unfixed among minima',sum(any(abs(t)!=TRUE and abs(t) not in M.fixed for t in F[i][2:4]) for i in bits(common)))
    for r in R:
        values=[weight(z&common) for t,a,b,z in r.lines]
        bad=[i for i,v in enumerate(values) if v]
        print('deviations',r.side,len(bad),min(values),max(values),bad[:5])
        J=set(j for t,a,b,z in r.lines for j in bits(z&common))
        print('labels',len(J),[F[i][:5] for i in sorted(J)[:5]])
        assert all(b==weight(z) for t,a,b,z in r.lines)
        assert all(b+weight(z^(((1<<len(F))-1)^common))==L+2*values[k] for k,(t,a,b,z) in enumerate(r.lines))
    for t,expected in [(Fraction(1,4000),'f20eea8ac98f5a85ad5e634d600bfb7582828e31c5951b5c54b8f8e204377e58'),(Fraction(3,10000),'f205a12cfdd84aebd7c447964fe94ef4866fae0db34bcabf4eb01044d180dc32')]:
        files,y=R[0].select(t)
        assert fingerprint(files)==expected
        print('witness',R[0].locate(t),expected)
    return L,common

def direct(p,R,L,common,h,k,den):
    F=p.chunks
    n=p.a.total
    base=0
    T=[]
    W=[]
    for j,(path,t,r,g,b,v) in enumerate(F):
        yes=den*v+n*(h*R[0].target[j]+k*R[1].target[j])
        no=(den+h+k)*n-yes
        base+=b*min(yes,no)
        if yes!=no:
            T.append(soft(r,g,yes>no))
            W.append(b*abs(yes-no))
    w=Work()
    G,V,count,loss=refine(p.clauses,T,W,w)
    fixed,I=extensions(p.a.source|p.a.gates.keys(),p.clauses,T,loss,w)
    print('direct',h,k,den,count,I[0],len(G),dict(w))
    assert I[0]
    x=fixed|address(I,0,w)
    assert all(satisfies(c,x) for c in p.clauses)
    r=R[int(k>h)]
    loc=r.locate(Fraction(abs(h-k),den))
    _,a,b,z=r.lines[loc]
    bound=den*a+n*(abs(h-k)*b+min(h,k)*L)
    expected=bound+2*n*min(h,k)*sum(F[i][4] for i in bits(z&common))
    mask=sum(1<<j for j,v in enumerate(labels(F,x)) if v!=r.target[j])
    print('agreement',expected==base+V,bound==base+V,mask==z,'gap',float(Fraction(expected-base-V,n*den)))
    assert bound<=base+V<=expected

if __name__=='__main__':
    p,R=build()
    L,common=axis(p,R)
    direct(p,R,L,common,3,2,10)
    direct(p,R,L,common,1,4,10)
