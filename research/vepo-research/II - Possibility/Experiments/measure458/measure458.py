from ext458 import *
def count(t,R,L):
    P,O,H=live(t,R,L)
    A=eligible(P,t.optional,set(),L)
    B=eligible(O,t.optional,set(),L)
    keep=sorted(set(A+B))
    order,price=profile(t,R,keep,A[0],L)
    tables0={j:tables(t,R[j],order,price,L) for j in keep}
    base={j:v for j,(v,s) in tables0.items()}
    hist=Counter()
    calls=0
    def visit(k,x,C,a,b):
        nonlocal calls
        calls+=1
        L.charge("nodes",1)
        if calls>200000:raise OverflowError("branch")
        L.charge("tests",len(a)*(len(a)+len(b)))
        threshold=min((C[j][1],j) for j in a)
        a=[i for i in a if (-C[i][0],i)<=threshold]
        value=min(C[j][9] for j in b)
        b=[j for j in b if -C[j][2]<=value]
        ceiling0=0
        floor0=0
        for i in a:
            p,q,_,h,u,_,same,v,w,_=C[i]
            if u<=ceiling0:continue
            for j in b:
                high=same if j==i else min(h+C[j][2],u+C[j][5]+min(-int(i>j),q+C[j][0]))
                ceiling0=max(ceiling0,high)
                if len(a)==1:
                    floor0=max(floor0,-v if j==i else -w-C[j][9])
        if ceiling0<=0:return
        if floor0==ceiling0:
            hist[ceiling0]+=1<<(len(order)-k)
            return
        assert k<len(order) and floor0<ceiling0
        bit=order[k]
        active=set(a+b)
        joint={}
        for j in active:
            mask,tab=tables0[j][1][bit]
            joint[j]=tab[x&mask]
        for on in (False,True):
            visit(k+1,x|(bit if on else 0),{j:add(C[j],joint[j][on]) for j in active},a,b)
    visit(0,0,base,A,B)
    hist[0]=(1<<len(order))-sum(hist.values())
    assert hist[0]>=0
    return hist

def show(t,R,L):
    k=L["nodes"]
    try:h=count(t,R,L)
    except OverflowError as e:
        if str(e)!="branch":raise
        print("abstain",t.n,L["tests"],flush=True)
        return 0
    assert max(h)=={4:7,6:49,7:4,10:33,11:2,12:3,14:1}.get(t.n,0)
    print("result",t.n,L["nodes"]-k,sorted(h.items()),L["tests"],flush=True)
    return max(h)
if __name__=="__main__":solve(show)
