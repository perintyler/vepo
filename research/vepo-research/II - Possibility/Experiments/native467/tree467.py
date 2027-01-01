from spelling_cost import Dictionary,Work,bits,subsets
from spelling_roots import retain
from length411 import acquire
from pathlib import Path
import ast,sys
from random import Random

def read():
    raw=Path(__file__).parent.parent/'budget466'/'repeat.log'
    menus={}
    budgets={}
    for line in raw.read_text().splitlines():
        if line.startswith('local '):
            n=int(line.split()[1])
            menus[n]=ast.literal_eval(line[line.index('['):line.index(']')+1])
        elif line.startswith('alloc '):budgets=dict(ast.literal_eval(line[6:]))
    return {n:(budgets.get(n,0),[v[3] for v in row if v[0]<=budgets.get(n,0)][-1]) for n,row in menus.items()}

def tree(t,i,order,price,L):
    first=[0,0]
    changes={}
    free=t.optional
    for m,_ in t.roots[i]:free^=m
    for m,tab in t.roots[i]+[(b,{0:0,b:0}) for b in bits(free)]:
        vs=[b for b in order if m&b]
        mask=0
        for b in vs:
            changes[b]=(mask,{})
            mask|=b
        def build(k,x,paid):
            L.charge("tree",1,2000000)
            if k==len(vs):return tab[x]-paid,tab[x]-paid
            b=vs[k]
            off=build(k+1,x,paid)
            on=build(k+1,x|b,paid+price[b])
            lo,hi=min(off[0],on[0]),max(off[1],on[1])
            changes[b][1][x]=((off[0]-lo,off[1]-hi),(on[0]-lo,on[1]-hi))
            return lo,hi
        a,b=build(0,0,0)
        first[0]+=a
        first[1]+=b
    return tuple(first),changes

def verify(t,selected,L,prune=True):
    # split variables with highest spread in the first derivative
    keep=retain(t,L) if prune else list(range(t.n))
    active=sorted(set(keep+selected))
    if set(keep)<=set(selected):return 0,t.old or t.new
    D={b:[] for b in bits(t.optional)}
    for i in active:
        free=t.optional
        for m,tab in t.roots[i]:
            free^=m
            for b in bits(m):
                L.charge("prices",len(tab)//2)
                D[b].extend(tab[x|b]-tab[x] for x in subsets(m^b))
        for b in bits(free):D[b].append(0)
    order=sorted(D,key=lambda b:(min(D[b])-max(D[b]),b))
    price={b:sorted(v)[len(v)//2] for b,v in D.items()}
    T={i:tree(t,i,order,price,L) for i in active}
    best=0
    mask=t.old or t.new
    def visit(k,x,C,A,B):
        nonlocal best,mask
        L.charge("nodes",1,200000)
        L.charge("compare",len(A)+len(B))
        hi=min(C[i][1] for i in A)
        B=[j for j in B if C[j][0]+best<hi]
        if not B:return
        low=min(C[i][0] for i in A)
        opt=min(C[j][1] for j in B)
        if low-opt>best:
            best=low-opt
            mask=t.fixed|x
        if k==len(order):return
        A=[i for i in A if C[i][0]<=hi]
        B=[j for j in B if C[j][0]<=opt and C[j][0]+best<hi]
        if not B:return
        b=order[k]
        mix={}
        for i in A+B:
            prev,m=T[i][1][b]
            mix[i]=m[x&prev]
        for on in (False,True):
            visit(k+1,x|(b if on else 0),{i:(C[i][0]+z[on][0],C[i][1]+z[on][1]) for i,z in mix.items()},A,B)
    visit(0,0,{i:T[i][0] for i in active},selected,[j for j in keep if j not in selected])
    assert score(t,selected,mask)==best
    return best,mask

def score(t,S,d):
    if not d:return 0
    v=t.mass+min(sum(tab[m&d] for m,tab in t.roots[i]) for i in S)
    return v-t.choose(d)[0]

def data():
    (a,_),(b,B)=acquire(sys.argv[1])
    W=Work()
    return {n:Dictionary(n,a[n],b[n],B[n],W) for n in sorted(a.keys()|b.keys())},W

def main():
    ts,W=data()
    source=read()
    L=Work()
    total=0
    try:
        for n,t in ts.items():
            budget,m=source[n]
            s=[i for i in range(n) if m>>i&1]
            v,d=verify(t,s,L)
            assert v==budget
            total+=v
            print("witness",n,v,hex(d),L["nodes"],flush=True)
        assert total==99
    finally:print("limits",n,dict(W),dict(L))
if __name__=="__main__":main()
