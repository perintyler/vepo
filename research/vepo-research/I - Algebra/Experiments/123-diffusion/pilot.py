from pathlib import Path
import json
from random import Random
from collections import Counter
from waves import Batch
from eliminate import _order
from math import prod
v,e,b=json.loads(Path(__file__).with_name('case.json').read_text())
batch=Batch(tuple(v),tuple(map(tuple,e)),(),b)
def cost(labels):return sum(w for i,j,w in e if labels[i]>=labels[j])
def run(h):
    rng=Random(123)
    s=1<<16
    unary=[[0]*h for i in v]
    shifts=[([0]*h,[0]*h) for _ in e]
    incident=[[] for i in v]
    for i,j,w in e:
        incident[i].append((j,w,0))
        incident[j].append((i,w,1))
    def improve(x):
        order=v.copy()
        for _ in range(8):
            rng.shuffle(order)
            for i in order:
                x[i]=min(range(h),key=lambda a:(sum(w for j,w,t in incident[i] if (x[j]>=a if t else a>=x[j])),a!=x[i]))
        return cost(x)
    bound=min(improve(rng.choices(range(h),k=len(v))) for _ in range(16))
    for r in range(151):
        for p in (range(len(e)) if r%2==0 else reversed(range(len(e)))):
            i,j,w=e[p]
            a,b=shifts[p]
            for x in range(h):
                delta=(min(w*s*(x>=y)-a[x]-b[y] for y in range(h))-unary[i][x])//2
                a[x]+=delta;unary[i][x]+=delta
            for y in range(h):
                delta=(min(w*s*(x>=y)-a[x]-b[y] for x in range(h))-unary[j][y])//2
                b[y]+=delta;unary[j][y]+=delta
        if r in (0,10,50,150):
            bound=min(bound,improve([min(range(h),key=t.__getitem__) for t in unary]))
            low=sum(map(min,unary))
            u=[[x-min(t) for x in t] for t in unary]
            forced=[t.copy() for t in u]
            for (i,j,w),(a,b) in zip(e,shifts):
                c=[[w*s*(x>=y)-a[x]-b[y] for y in range(h)]for x in range(h)]
                m=min(map(min,c));low+=m
                for z in range(h):
                    forced[i][z]+=min(c[z][p]+u[j][p] for p in range(h))-m
                    forced[j][z]+=min(c[p][z]+u[i][p] for p in range(h))-m
            d=[sum(a<=bound*s-low for a in x) for x in forced]
            size=sum(prod(d[x] for x in [i,*t]) for i,t in _order(batch))
            print(h,r,bound,low/s,Counter(d),size)
for h in (3,4):run(h)
