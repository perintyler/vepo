from min414 import *
def grid(a,b,best,L):
    L.add("grid",len(a)*len(b))
    d={}
    for i,v in enumerate(a):
        for j,w in enumerate(b):
            gap=v+w-best[i+j]
            assert gap>=0
            def pred(x,y):
                z,t,_=d[x,y]
                return max(z,gap),t+gap,(x,y)
            d[i,j]=min(([pred(i-1,j)] if i else [])+([pred(i,j-1)] if j else []) or [(gap,gap,None)])
    at=len(a)-1,len(b)-1
    peak,total,_=d[at]
    path=[]
    while at:
        path.append(at)
        at=d[at][2]
    return peak,total,path[::-1]

def project(ts,curves):
    L=Lim()
    best,out=outside(curves,L)
    rows=[]
    for (t,old),c,r in zip(ts,curves,out):
        if len(c)>1:
            peak,total,path=grid(c,r,best,L)
            rows.append((peak,t.k,len(c)-1))
    print("lower",sorted(rows,reverse=True)[:25],dict(L))
    return best,out
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    project(ts,curves)
