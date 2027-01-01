from support455 import *
from priority451 import eligible
from probe405 import learn,walk
from collections import Counter

def profile(t,R,A,i,L):
    D={b:[] for b in bits(t.optional)}
    U={b:0 for b in D}
    for j in A:
        free=t.optional
        for m,tab in R[j]:
            free^=m
            for b in bits(m):
                L.charge("marginals",len(tab)//2)
                for x in subsets(m^b):
                    p,o,h=tab[x]
                    a,c,d=tab[x|b]
                    D[b].append(a-p)
                    if j==i:U[b]=max(U[b],abs(h-p-d+a))
        for b in bits(free):D[b].append(0)
    price={b:sorted(d)[len(d)//2] for b,d in D.items()}
    return sorted(D,key=lambda b:(-U[b],min(D[b])-max(D[b]),b)),price

def add(x,y):
    return tuple(a+b for a,b in zip(x,y,strict=True))
def sub(x,y):
    return tuple(a-b for a,b in zip(x,y,strict=True))
def tables(t,F,order,price,L):
    initial=(0,)*7
    steps={b:{} for b in order}
    rest=t.optional^reduce(or_,(m for m,_ in F),0)
    for m,tab in F+[(b,{0:(0,0,0),b:(0,0,0)}) for b in bits(rest)]:
        def build(vs,x,paid):
            L.charge("rows_tree",1,2000000)
            if not vs:
                p,o,h=tab[x]
                return (paid-p,p-paid,paid-o,h-paid,h-p,p-o,h-o)
            b=vs[0]
            lo=build(vs[1:],x,paid)
            hi=build(vs[1:],x|b,paid+price[b])
            z=tuple(map(max,lo,hi))
            steps[b][x]=(sub(lo,z),sub(hi,z))
            return z
        vs=[b for b in order if b&m]
        initial=add(initial,build(vs,0,0))
        used=0
        for b in vs:
            steps[b]=(used,steps[b])
            used|=b
    return initial,steps

def solve_one(t,R,L,verbose=False):
    P,O,H=live(t,R,L)
    A=eligible(P,t.optional,set(),L)
    B=eligible(O,t.optional,set(),L)
    keep=sorted(set(A+B))
    bounds=ceiling(R)
    best=0
    winner=t.old
    calls=0
    def tryit(x):
        nonlocal best,winner
        v=gap(t,R,x,L)
        if v>best:best,winner=v,x
    rng=Random(457)
    for x in [t.old,t.new]+[t.fixed|(rng.getrandbits(t.optional.bit_length())&t.optional) for _ in range(128)]:tryit(x)
    for i in sorted(A,key=lambda j:-bounds[j]):
        if best>=bounds[i]:continue
        order,price=profile(t,R,keep,i,L)
        tables0={j:tables(t,R[j],order,price,L) for j in keep}
        base={j:v for j,(v,s) in tables0.items()}
        def visit(k,x,C):
            nonlocal calls
            calls+=1
            L.charge("nodes",1)
            if calls>200000:raise OverflowError("branch")
            L.charge("tests",len(C))
            p,q,_,h,u,_,same=C[i]
            if u<=best or any(p+C[j][1]<int(i>j) for j in keep if j!=i):return
            if all((same if j==i else min(h+C[j][2],u+C[j][5]+min(-int(i>j),q+C[j][0])))<=best for j in B):return
            if k==len(order):
                old=best
                tryit(t.fixed|x)
                assert best>old
                return
            b=order[k]
            joint={}
            for j in keep:
                mask,tab=tables0[j][1][b]
                joint[j]=tab[x&mask]
            high=joint[i][1][4]>joint[i][0][4]
            for on in (high,not high):
                visit(k+1,x|(b if on else 0),{j:add(C[j],joint[j][on]) for j in keep})
        visit(0,0,base)
        if verbose:print("position",t.n,i,bounds[i],best,calls,flush=True)
    assert gap(t,R,winner,L)==best
    return best,winner

def show(t,R,L):
    try:z,d=solve_one(t,R,L,True)
    except OverflowError as e:
        if str(e)!="branch":raise
        print("abstain",t.n)
        return 0
    tree=learn(tuple(s for s in t.words if t.index[s]&d),t.profile,2,Q:=Counter())
    h=sum(w*walk(tree,s)[0] for s,w in t.profile.items())
    o=t.replay(d)
    assert h-o==z
    print("result",t.n,z,hex(d),h,o,dict(Q),flush=True)
    return z
if __name__=="__main__":solve(show)
