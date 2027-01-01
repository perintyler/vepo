from chord439 import *
def score(line,i):
    x,y=line
    return (16-i)*x+i*y
def classify(V,U):
    endpoint={}
    custom={}
    best={}
    for i in range(1,16):
        for j in (0,16):
            pts=[(i,j)]
            trained=[0]*17
            fixed=0
            for f,g in zip(V,U,strict=True):
                c=min(score(l,i) for l in g)
                d=min(score(l,j) for l in g)
                regrets=[max(score(l,i)-c,score(l,j)-d) for l in f]
                fixed=max(fixed,min(regrets))
                for r in range(17):
                    k=min(range(len(f)),key=lambda m:score(f[m],r))
                    trained[r]=max(trained[r],regrets[k])
            best[i,j]=min((Fraction(z,16),r) for r,z in enumerate(trained))
            custom[i,j]=Fraction(fixed,16)
            endpoint[i,j]=Fraction(trained[j],16)
    for tab in [endpoint,best,custom]:
        print("cut",tab[8,0],tab[8,16],min((max(tab[i,0],tab[i,16]),i,tab[i,0],tab[i,16]) for i in range(1,16)),flush=True)
    return endpoint,best,custom
def main():
    ts,order,L=load()
    parts={n:per_length(t,L) for n,t in ts.items()}
    W=Work()
    U=balanced(parts.values(),W)
    a,b=[f[0][0] for f in U],[f[-1][1] for f in U]
    x=get("joint438")
    V=prefixes(ts,x,L)
    classify(V,U)
    T=Work()
    out=balanced([v for m,v in parts.items() if m!=6],T)
    print("work",dict(L),dict(W),dict(T))
    for weights in [WEIGHTS,[(16-i,i) for i in range(17)]]:
        O={(u,v):[evaluate(f,u,v) for f in out[::-1]] for u,v in weights}
        lo,hi=0,862
        while lo+1<hi:
            h=(lo+hi)//2
            Q=Work()
            try:far=project(ts[6],a,b,O,100,h,False,Q)
            except OverflowError:
                print("cap",h,dict(Q))
                break
            if far==100:hi=h
            else:lo=h
            print(len(O),h,far,dict(Q),flush=True)
        print("bound",lo+1,hi)
if __name__=="__main__":main()
