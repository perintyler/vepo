from guard435 import *
from grid431 import get

def report(V,a,b):
    data=defaultdict(list)
    for k,(H,x,y) in enumerate(zip(V,a,b,strict=True)):
        R=[(p-x,q-y) for p,q in H]
        for label,r in [("older",R[0]),("newer",R[-1]),("equal",min(R,key=sum)),("switch",min([R[0],R[-1]],key=max)),("fixed",min(R,key=max))]:
            data[label].append((max(r),k,r))
        data["free"].append((max(R[0][0],R[-1][1]),k))
        data["mix"].append((upper(R)[0],k))
    for label,row in data.items():
        print(label,max(row),sum(x[0]>758 for x in row),sorted(row,reverse=True)[:3])
    return data

def cheap(ts,L):
    out={}
    remain=[t for n,t in ts.items() if n!=6]
    prices=[metrics(t) for t in remain]
    curves=endpoints({t.n:t for t in remain},L)
    for u,v in WEIGHTS:
        parts=[]
        for t,(positive,marg),row in zip(remain,prices,curves):
            z=[4*(u*x+v*y) for x,y in row]
            if u*v:
                for p in (asdouble(positive),marg):
                    data=joint(t,p,u,v,L)
                    z=[max(x,-(-(y)//4)*4) for x,y in zip(z,data,strict=True)]
            parts.append([x//4 for x in z])
        out[u,v]=product_min(parts,L)[::-1]
    return out
def main():
    ts,order,L=load()
    a,b=costs(ts,L)
    x=get("joint438")
    assert sorted(order)==sorted(x)
    report(prefixes(ts,x,L),a,b)
    W=Work()
    O=cheap(ts,W)
    print("work",dict(L),dict(W),flush=True)
    for label,C in [("end",{p:r for p,r in O.items() if 0 in p}),("priced",O)]:
        lo,hi=-1,758
        while lo+1<hi:
            h=(lo+hi)//2
            Q=Work()
            try:far=project(ts[6],a,b,C,100,h,False,Q)
            except OverflowError:
                print("cap",label,h,dict(Q))
                break
            if far==100:hi=h
            else:lo=h
            print(label,h,far,dict(Q),flush=True)
        print("bounds",label,lo+1,hi)
if __name__=="__main__":main()
