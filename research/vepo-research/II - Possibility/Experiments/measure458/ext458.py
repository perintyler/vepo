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
    return sorted(D,key=lambda b:(min(D[b])-max(D[b]),-U[b],b)),price

def add(x,y):
    return tuple(a+b for a,b in zip(x,y,strict=True))
def sub(x,y):
    return tuple(a-b for a,b in zip(x,y,strict=True))
def tables(t,F,order,price,L):
    initial=(0,)*10
    steps={b:{} for b in order}
    rest=t.optional^reduce(or_,(m for m,_ in F),0)
    for m,tab in F+[(b,{0:(0,0,0),b:(0,0,0)}) for b in bits(rest)]:
        def build(vs,x,paid):
            L.charge("rows_tree",1,2000000)
            if not vs:
                p,o,h=tab[x]
                return (paid-p,p-paid,paid-o,h-paid,h-p,p-o,h-o,o-h,paid-h,o-paid)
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

