from ext458 import *
def count(t,R,L,block=8):
    P,O,H=live(t,R,L)
    A=eligible(P,t.optional,set(),L)
    B=eligible(O,t.optional,set(),L)
    keep=sorted(set(A+B))
    order,price=profile(t,R,keep,A[0],L)
    tables0={j:tables(t,R[j],order,price,L) for j in keep}
    base={j:v for j,(v,s) in tables0.items()}
    hist=Counter()
    key=order[-block:]
    end=len(order)-len(key)
    evaluate=suffix(t,R,keep,key,L)
    calls=0
    def visit(k,x,C,a,b):
        nonlocal calls
        calls+=1
        L.charge("nodes",1)
        if calls>2000000:raise OverflowError("branch")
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
        if k==end:
            evaluate(x,a,b,hist)
            return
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

def strict(z,current,G,w):
    f=G^(((G|z)-current)&G)
    return f-(f>>(w-1))

def choose(a,b,m):
    return a^((a^b)&m)

def suffix(t,R,keep,key,L):
    w=1+max(1,((t.n-1)*t.mass).bit_length())
    size=1<<len(key)
    L.charge("widths",w*size)
    suffix_mask=sum(key)
    lanes=list(subsets(suffix_mask))
    G=sum(1<<(j*w+w-1) for j in range(size))
    one=G>>(w-1)
    tables={}
    for i in keep:
        vec=[]
        for mask,tab in R[i]:
            m=mask&~suffix_mask
            values={}
            L.charge("build_lanes",size<<m.bit_count())
            for x in subsets(m):
                p=o=h=0
                for j,y in enumerate(lanes):
                    a,b,c=tab[x|(mask&y)]
                    p+=a<<(w*j)
                    o+=b<<(w*j)
                    h+=c<<(w*j)
                values[x]=p,o,h
            if not m and vec and vec[-1][0]==0:
                values[0]=add(vec.pop()[1][0],values[0])
            vec.append((m,values))
        tables[i]=vec
    def evaluate(x,A,B,hist):
        L.charge("blocks",1,200000)
        L.charge("lanes",size)
        P=O=H=None
        wide=1
        for i in sorted(set(A+B)):
            p=o=h=0
            for m,values in tables[i]:
                a,b,c=values[x&m]
                p+=a
                o+=b
                h+=c
            wide+=3*len(tables[i])
            if i in A:
                if P is None:P,H=p,h
                else:
                    mask=strict(p,P,G,w)
                    P,H=choose(P,p,mask),choose(H,h,mask)
                    wide+=12
            if i in B:
                if O is None:O=o
                else:
                    O=choose(O,o,strict(o,O,G,w))
                    wide+=9
        gap=H-O
        L.charge("wide",wide)
        if not gap:return
        assert gap>=0 and gap&G==0
        def collect(mask,v,d):
            if d==w-1:
                if v:hist[v]+=mask.bit_count()
                return
            yes=mask&(gap>>d)
            if yes:collect(yes,v|(1<<d),d+1)
            if mask^yes:collect(mask^yes,v,d+1)
            L.charge("splits",1)
        collect(one,0,0)
    return evaluate

def show(t,R,L):
    if t.n!=6:return 0
    hist=count(t,R,L)
    assert max(hist)==49
    print("result",t.n,sorted(hist.items()),dict(L),flush=True)
    return max(hist)
if __name__=="__main__":solve(show)
