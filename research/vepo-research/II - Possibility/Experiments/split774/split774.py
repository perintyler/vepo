from pin774 import *
from bracket772 import double
from math import gcd

def run():
    args,z,d,counts,prices,cap,_,_=double()
    n=z.counts[d]
    prior=(Path(__file__).parent.parent/'bracket772/scope.log').read_text().splitlines()
    line=prior[-1]
    sets=ast.literal_eval('('+line[line.index('['):].replace('] [','],[')+')')
    def point(x):
        return sum(prices[i] for i in x),sum(n-k if i in x else k for i,k in enumerate(counts)),frozenset(x)
    ref=list(map(point,sets))
    trials=0
    lower=[]
    upper=[]
    for yes in (False,True):
        sign=z.signs[400] if yes else -z.signs[400]
        assert (400 in ref[yes][2])==yes
        lb=int(line.split()[1])
        for k in range(8):
            if k:
                A=hi[0]-lo[0]
                B=lo[1]-hi[1]
                g=gcd(A,B)
                a,b=A//g,B//g
            elif yes:a,b=1,n*len(counts)+1
            else:a,b=sum(prices)+1,1
            w=Budget()
            x,h,c,t,r=solve(z,d,counts,w,prices,a,b,sign)
            assert (400 in x)==yes
            M=a*h+b*c
            assert (h,c)==point(x)[1::-1]
            lb=max(lb,(M-b*cap+a-1)//a)
            trials+=w['trials']
            assert trials<=40000000
            print("step",yes,k,c,h/n,lb/n,trials)
            print("point",yes,k,a,b,M,h,t,r,sorted(x))
            if not k:
                lo,hi=(point(x),ref[1]) if yes else (ref[0],point(x))
                assert lo[0]<=cap<hi[0] and hi[1]<lo[1]
                continue
            lineval=a*lo[1]+b*lo[0]
            assert M<=lineval==a*hi[1]+b*hi[0]
            if M==lineval:break
            assert lo[0]<c<hi[0]
            if c<=cap:lo=point(x)
            else:hi=point(x)
            if lb==lo[1]:break
        assert lb<=lo[1]
        bill,old,new,ctrl=witness(*args,lo[2],d)
        assert bill[1]==lo[0]
        lower.append(lb)
        upper.append(lo[1])
        print("branch",yes,lo[0],hi[0],bill,lb/n,lo[1]/n,(lo[1]-lb)/n)
        print("bound",yes,lb,lo[1],hi[1],sorted(lo[2]),sorted(hi[2]),dict(ctrl))
    print("global",min(lower)/n,min(upper)/n,(min(upper)-min(lower))/n)
if __name__=='__main__':run()
