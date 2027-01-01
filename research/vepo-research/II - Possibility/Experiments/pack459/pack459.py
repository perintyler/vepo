from encode459 import *
def count(t,R,L):
    P,O,H=live(t,R,L)
    A=eligible(P,t.optional,set(),L)
    B=eligible(O,t.optional,set(),L)
    keep=sorted(set(A+B))
    order,price=profile(t,R,keep,A[0],L)
    tables0={j:tables(t,R[j],order,price,L) for j in keep}
    base={j:v for j,(v,s) in tables0.items()}
    baseV,updates,size,width,terms=packer(R,keep,order,L)
    memo={}
    stride=len(order)+1
    calls=0
    def visit(k,x,C,a,b,V):
        nonlocal calls,size
        calls+=1
        L.charge("nodes",1)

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
        if ceiling0<=0:return 0
        if floor0==ceiling0:
            return 1<<(ceiling0*stride+len(order)-k)
        assert k<len(order) and floor0<ceiling0
        spec=key(k,a,b,V)
        if spec in memo:
            L.charge("hits",1)
            return memo[spec]
        bit=order[k]
        active=set(a+b)
        joint={}
        poly={}
        for j in active:
            mask,tab=tables0[j][1][bit]
            joint[j]=tab[x&mask]
            mask,tab=updates[j][bit]
            poly[j]=tab[x&mask]
        packed=0
        for on in (False,True):
            packed+=visit(k+1,x|(bit if on else 0),{j:add(C[j],joint[j][on]) for j in active},a,b,{j:add(V[j],poly[j][on]) for j in active})
        if len(memo)>=200000:raise OverflowError("branch")
        size+=sum(1+v.bit_length()//8 for v in (*spec,packed))
        if size>96<<20:raise OverflowError("payload")
        memo[spec]=packed
        return packed
    z=visit(0,0,base,A,B,baseV)
    L.charge("memo",len(memo))
    hist=Counter()
    while z:
        w=z&-z
        k=(w.bit_length()-1)//stride
        hist[k]=(z>>(stride*k))% (1<<stride)
        z-=hist[k]<<(stride*k)
    del memo
    hist[0]=(1<<len(order))-sum(hist.values())
    assert hist[0]>=0
    return hist

def show(t,R,L):
    if t.n not in (6,7,10):return 0
    k=L["nodes"]
    try:h=count(t,R,L)
    except OverflowError as e:
        if str(e) not in ("branch","payload"):raise
        print("abstain",t.n,str(e),L["nodes"]-k,dict(L),flush=True)
        return 0
    assert max(h)=={4:7,6:49,7:4,10:33,11:2,12:3,14:1}.get(t.n,0)
    print("result",t.n,L["nodes"]-k,sorted(h.items()),dict(L),flush=True)
    return max(h)
if __name__=="__main__":solve(show)
