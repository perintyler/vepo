from git_line_order import load
from line_wire import offsets
from measure_wire import align
from itertools import product
from math import prod
from estimate import *

def options(a,b):
    j=offsets(a)
    pos=0
    parts=[]
    for i,h,text in align(a,b):
        old=a[j[i]:j[i+h]]
        parts.append([(a[pos:j[i]],1)])
        r=[(text,1)]
        if text!=old and abs(len(text)-len(old))<=32:
            r.append((old,1))
        parts.append(r)
        pos=j[i+h]
    parts.append([(a[pos:],1)])
    assert b''.join(m[0][0] for m in parts)==b
    return parts

ids,_,regular,opaque,source=load()
print(ids[-1],source)
cost=Counter()
work=Counter()
for path,versions in sorted(regular.items()):
    for (_,a),(_,b) in zip(versions[:-1],versions[1:-1]):
        width=len(a)+len(b)
        if cost['cases']>=30 or len(a)>15000 or len(b)>15000 or not a or not b or a==b or cost['aligned']+width>2000000:
            continue
        cost['aligned']+=width
        menus=options(a,b)
        if sum(max(len(x) for x,_ in m)-min(len(x) for x,_ in m) for m in menus)>256:
            continue
        N=prod(len(m) for m in menus)
        if N<2:
            continue
        f=Family(menus,len(b))
        if f.total<=1:
            continue
        c=Counter()
        lo,hi=estimate(f,128,10,c)
        check=-1
        if N<=8192 and N+cost['vectors']<=100000 and N*len(b)<=30000000:
            cost['vectors']+=N
            d=Counter(b''.join(t[0] for t in r) for r in product(*menus) if sum(len(t[0]) for t in r)==len(b))
            check=len(d)
            assert sum(d.values())==f.total
            exact=Fraction(sum(f.total**128-(f.total-v)**128 for v in d.values()),f.total**128)
            assert lo<=exact<=hi
            cost['verified']+=1
            cost['distinct']+=check
            cost['duplicates']+=f.total-check
        cost['cases']+=1
        cost['bytes']+=len(b)
        work.update(c)
        print(len(a),len(b),N.bit_length()-1,f.total,check,float(lo),float(hi),c['prefix'],c['jump_bytes'],c['byte_edges'],flush=True)
        assert work['prefix']<=2800000
print(cost,work)
