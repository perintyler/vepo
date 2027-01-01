from allow776 import *
from choice776 import solve
from math import gcd

def run():
    args,z,d,counts,prices,L,_,_=double()
    n=z.counts[d]
    directory=Path(__file__).parent.parent
    log=(directory/'caps775/scope.log').read_text().splitlines()
    inc=int(next(l for l in log if l.startswith('solution True ')).split()[2])
    prior=(directory/'split774/scope.log').read_text().splitlines()
    old=next(s for s in prior if s.startswith('bound False '))
    sets=ast.literal_eval('('+old[old.index('['):old.rindex(']')+1].replace('] [','],[')+')')
    trials=0
    for yes in (False,True):
        forced={-z.signs[400],z.signs[1464] if yes else -z.signs[1464]}
        ref=sets[yes]
        assert (1464 in ref)==yes and 400 not in ref
        endpoint=sum(prices[i] for i in ref),sum(n-t if i in ref else t for i,t in enumerate(counts))
        best=None
        for k in range(6):
            if k==0:
                a,b=(1,n*len(counts)+1) if yes else (sum(prices)+1,1)
            else:
                a,b=hi[0]-lo[0],lo[1]-hi[1]
                g=gcd(a,b)
                a,b=a//g,b//g
            w=Budget()
            x,h,c,t,r=solve(z,d,counts,w,prices,a,b,forced)
            M=a*h+b*c
            trials+=w['trials']
            assert trials<=40000000
            lb=(M-b*L+a-1)//a
            best=max(best or (lb,a,b),(lb,a,b))
            print('step',yes,k,c,h/n,lb/n,trials)
            print('exact',yes,k,a,b,M,h,r,t,sorted(x))
            if lb>inc:break
            if not k:
                lo,hi=((c,h),endpoint) if yes else (endpoint,(c,h))
                assert lo[0]<=L<hi[0] and lo[1]>hi[1]
                continue
            score=a*lo[1]+b*lo[0]
            assert M<=score==a*hi[1]+b*hi[0]
            if M==score:break
            assert lo[0]<c<hi[0]
            if c<=L:lo=c,h
            else:hi=c,h
        lb,a,b=best
        if lb>inc:
            print('excluded',yes,(lb-inc)/n)
            continue
        w=Budget()
        try:
            result=exact(z,d,counts,prices,L,inc,a,b,w,forced)
            if not result:
                print('empty',yes,dict(w))
                continue
            x,h,g,r=result
            assert (1464 in x)==yes and 400 not in x
            f,k=z.address(x,w)
            assert f==d and z.select(f,k,w)==x
            bill,old,new,ctrl=witness(*args,x,d)
            assert bill[1]==g
            print('ok',yes,h/n,bill,r,dict(w))
            print('solution',yes,h,k,sorted(x),dict(ctrl))
        except OverflowError as e:print('unknown',yes,str(e),dict(w))
if __name__=='__main__':run()
