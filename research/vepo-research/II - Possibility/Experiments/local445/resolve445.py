from propagate445 import *
def relax(H,x,y):
    if min(x,y)<0:return None
    # Lower floor for each coordinate, allowing mixtures even of unsupported trees
    for t in knots(H):
        v=t.numerator
        u=t.denominator-v
        z=evaluate(H,u,v)
        if z>u*x+v*y:return None
    a=max([0]+[-((t.numerator*y-evaluate(H,t.denominator-t.numerator,t.numerator))//(t.denominator-t.numerator)) for t in knots(H)])
    b=max([0]+[-(((t.denominator-t.numerator)*x-evaluate(H,t.denominator-t.numerator,t.numerator))//t.numerator) for t in knots(H)])
    return a,b
def prove(parts,X,Y,L):
    A=X[:]
    B=Y[:]
    need=[(0,0)]*len(parts)
    for it in range(100):
        changes=0
        for ix,(n,H,i,j) in enumerate(parts):
            u,v=need[ix]
            x=min(A[i:j])+u
            y=min(B[i:j])+v
            z=relax(H,x,y)
            L.charge("cells",j-i)
            if z is None:
                print("refute",it,n,i,j,x,y,H)
                return False
            if z!=(u,v):
                changes+=1
                for k in range(i,j):
                    A[k]-=z[0]-u
                    B[k]-=z[1]-v
                need[ix]=z
        if not changes:break
    print("relax",it,min(A),min(B))
    hard=[]
    for ix,(n,H,i,j) in enumerate(parts):
        u,v=need[ix]
        x=min(A[i:j])+u
        y=min(B[i:j])+v
        if not any(a<=x and b<=y for a,b in H):hard.append((n,i,j,x,y,H))
    print("unsupported",len(hard),hard[:6])
    return True
def main():
    ts,order,L=load()
    x=get("joint438")
    data=list(budgets(ts,x,L))
    X,Y=map(list,zip(*[(a,b) for (rows,a,b),m in data]))
    parts=segments(x,data)
    W=Work()
    C=pairedcuts(data,parts,X,Y,W)+more(parts,X,Y)
    for s in candidates(C,20,W):
        print("size",len(s),sorted(s))
        prove([p for p in parts if p[0] not in s],X,Y,W)
    print(dict(W))
if __name__=="__main__":main()
