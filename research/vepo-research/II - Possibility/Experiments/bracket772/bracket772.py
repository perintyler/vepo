from graded772 import *
from math import gcd
def search(z,d,counts,prices,cap,lo,hi,echo=False):
    lower=0
    trials=0
    n=z.counts[d]
    tight=False
    for step in range(15):
        assert lo[0]<=cap<hi[0] and lo[1]>hi[1]
        a,b=hi[0]-lo[0],lo[1]-hi[1]
        q=gcd(a,b)
        a,b=a//q,b//q
        w=Budget()
        x,h,c,t,r=solve(z,d,counts,w,prices,a,b)
        trials+=w["trials"]
        assert trials<=40000000
        M=a*h+b*c
        line=a*lo[1]+b*lo[0]
        assert M<=line==a*hi[1]+b*hi[0]
        lower=max(lower,(M-b*cap+a-1)//a)
        if echo:
            print('step',step,lo[0],hi[0],c,h/n,lower/n,t,trials)
            print('oracle',step,a,b,M,h,r,sorted(x))
        if M==line:
            tight=True
            break
        assert lo[0]<c<hi[0]
        if c<=cap:lo=c,h,x
        else:hi=c,h,x
        if lower==lo[1]:break
    return lower,lo,hi,tight,step+1

def double():
    args=next(args for key,args in cases() if key=='double')
    path=Path(__file__).parent.parent
    z=EffectSpectrum(*args)
    d,cap=426,65536
    n=z.counts[d]
    prices=[size for p,q,size in args[-1]]
    line=next(line for line in (path/'gradient769/scope.log').read_text().splitlines() if line.startswith('counts double 426 '))
    counts=ast.literal_eval(line.split('426 ',1)[1])
    def endpoint(cheap):
        line=next(s for s in (path/'bills771/scope.log').read_text().splitlines() if s.startswith('exact double 426 '+str(cheap)+' '))
        x=frozenset(ast.literal_eval(line[line.index('['):line.index(']')+1]))
        h=int(line.split()[4])
        assert sum(n-u if j in x else u for j,u in enumerate(counts))==h
        assert z.address(x,Budget())==(d,int(line.split()[6]))
        return sum(prices[j] for j in x),h,x
    return args,z,d,counts,prices,cap,endpoint(True),endpoint(False)

if __name__=='__main__':
    args,z,d,counts,prices,cap,lo,hi=double()
    n=z.counts[d]
    lb,lo,hi,tight,k=search(z,d,counts,prices,cap,lo,hi,True)
    bill,_,_,ctrl=witness(*args,lo[-1],d)
    assert bill[1]==lo[0] and lb<=lo[1]
    print('result',k,tight,lo[0],hi[0],bill,lb/n,lo[1]/n,(lo[1]-lb)/n,dict(ctrl))
    print('bound',lb,lo[1],hi[1],sorted(lo[2]),sorted(hi[2]))
