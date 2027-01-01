from union444 import *
def segments(x,data):
    alive={}
    done=[]
    for i,((rows,a,b),_) in enumerate(data):
        if i:
            n=len(x[i-1])
            if n in alive:done.append((*alive.pop(n),i))
        for n,H in rows.items():
            if n not in alive:alive[n]=(n,H,i)
            else:assert H==alive[n][1]
        assert rows.keys()==alive.keys()
    done.extend((*v,len(data)) for v in alive.values())
    return sorted(done)
def forces(parts,X,Y):
    return {n for n,H,i,j in parts if min(X[i:j])==min(Y[i:j])==0}
def pairedcuts(data,parts,X,Y,L):
    C=cuts(data,L)
    left=sorted(range(len(X)),key=X.__getitem__)[:12]
    right=sorted(range(len(Y)),key=Y.__getitem__)[:12]
    for i in left:
        for j in right:
            if i==j:continue
            L.charge("locate",len(parts))
            rows={n:H for n,H,s,t in parts if s<=min(i,j) and max(i,j)<t}
            for q in sorted(set(chain.from_iterable(knots(h) for h in rows.values()))):
                u,v=q.denominator-q.numerator,q.numerator
                L.charge("terms",sum(map(len,rows.values())))
                costs={n:evaluate(h,u,v) for n,h in rows.items()}
                need=sum(costs.values())-u*X[i]-v*Y[j]
                if need>0:C.append(((i,j),costs,need))
    return C
def verify(parts,X,Y,s,L):
    A=X[:]
    B=Y[:]
    for n,H,i,j in parts:
        if n in s:continue
        a,b=min(X[i:j]),min(Y[i:j])
        z,w=min(H,key=lambda p:(max(p[0]*(b+1),p[1]*(a+1)),sum(p)))
        L.charge("assign",j-i)
        for k in range(i,j):
            A[k]-=z
            B[k]-=w
    return min(A),min(B)
def main():
    ts,order,L=load()
    x=get("joint438")
    data=list(budgets(ts,x,L))
    X,Y=map(list,zip(*[(a,b) for (rows,a,b),m in data]))
    assert min(X)==min(Y)==0 and max(m for _,m in data)<=1516
    parts=segments(x,data)
    D=forces(parts,X,Y)
    print("intervals",len(parts),"lengths",len(set(n for n,*_ in parts)),"forced",len(D),sorted(D))
    W=Work()
    C=pairedcuts(data,parts,X,Y,W)
    print("cuts",len(C),dict(W))
    for cap in range(max(17,len(D)),len(D)+18):
        seen=0
        for s in candidates(C,cap,W):
            seen+=1
            assert D<=s
            margins=verify(parts,X,Y,s,W)
            if min(margins)>=0:
                print("feasible",cap,seen,len(s),sorted(s),margins,dict(W))
                return
            if seen>=25:break
        print("cap",cap,seen,dict(W))
if __name__=="__main__":main()
