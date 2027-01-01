"""Winner identity changes precisely at the specified proportions on mixed words."""
from itertools import product
from collections import Counter


def table(w,on):
    f=Counter(w)
    z=sum(w)+1
    b=len(w)+1
    out={}
    for x in f:
        row={i:len(w)*b+1 for i in f}
        row[x]=0
        if on:
            row[z]=b
        for i in f:
            delta=len(w)*(x==i)-f[i]
            row[z+1+2*i]=b-delta
            row[z+2+2*i]=b+delta
        out[x]=row
    return out


def answer(rows,w):
    if len(w)<2:
        return None
    return min(((sum(rows[x][c] for x in w),c)
                for c in set.intersection(*(set(rows[x]) for x in w))),default=None)


def ratio(v,w):
    return bool(v) and all(v.count(i)*len(w)==w.count(i)*len(v) for i in set(v+w))


def run(where,build=False):
    hits=n=0
    for w in [[0,1],[0,0,1],[2,5,2,1]]:
        h,g=table(w,True),table(w,False)
        for l in range(2,7):
            for word in product(h,repeat=l):
                v=list(word)
                a,b=answer(h,v),answer(g,v)
                assert (a!=b)==ratio(v,w)==(a[1]==sum(w)+1)
                hits+=int(a!=b)
                n+=1
    print(n,"cost comparisons,",hits,"exact profile hits")
