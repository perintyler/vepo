from local445 import *
def more(parts,X,Y):
    new=[]
    for e,(U,V) in enumerate([(X,Y),(Y,X)]):
        for k,cap in enumerate(U):
            c={n:(H[-1][0] if e==0 else H[0][1]) for n,H,i,j in parts if i<=k<j and min(V[i:j])==0}
            if sum(c.values())>cap:new.append(((k,e),c,sum(c.values())-cap))
    return new
def main():
    ts,order,L=load()
    x=get("joint438")
    data=list(budgets(ts,x,L))
    X,Y=map(list,zip(*[(a,b) for (rows,a,b),m in data]))
    parts=segments(x,data)
    W=Work()
    C=pairedcuts(data,parts,X,Y,W)
    s=next(candidates(C,20,W))
    print("old",sorted(s),verify(parts,X,Y,s,W))
    C+=more(parts,X,Y)
    print("count",len(C))
    for cap in range(20,26):
        for s in candidates(C,cap,W):
            m=verify(parts,X,Y,s,W)
            print(cap,sorted(s),m)
            if min(m)>=0:
                print(dict(W))
                return
            for n in sorted({n for n,H,i,j in parts}-s):
                if min(verify(parts,X,Y,s|{n},W))>=0:
                    print("extra",n,dict(W))
                    return
        print("failed",cap,dict(W))
if __name__=="__main__":main()
