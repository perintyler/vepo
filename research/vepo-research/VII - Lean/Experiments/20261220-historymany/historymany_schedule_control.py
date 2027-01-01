"""Extend dense old rows through all parent subsets in a fixed order."""
from itertools import permutations
from historymutual_center_control import table
from historymutual_max_control import observe
from historymutual_raw_control import words
from historylong_distance_control import schedules


def extend(rows,fresh,edges):
    r=rows.copy()
    for x in fresh:
        r[x]={x:0}
        for y,p in edges:
            if x!=y:
                continue
            for c,t in r[p].items():
                if c not in r[x] or t+1<r[x][c]:
                    r[x][c]=t+1
    return r


def allcases(d,w):
    assert set(w)=={0,1}
    for fresh,e in schedules(d):
        h,g=[extend(table(w,b),fresh,e) for b in (True,False)]
        arity=max((sum(y==x for y,_ in e) for x in fresh),default=0)
        for u in words:
            names=sorted(set(u))
            for labels in permutations([0,1]+fresh,len(names)):
                f=dict(zip(names,labels,strict=True))
                v=[f[i] for i in u]
                yield arity,u,v,observe(h,v),observe(g,v)


def run(where,build=False):
    bins=[0]*4
    for d in range(3):
        for m,_,_,a,b in allcases(d,[0,1]):
            assert a[0]==b[0]
            bins[m]+=1
    assert min(bins)>0
    print("ordered maxima comparisons at actual maximum parent counts zero through three",bins)
