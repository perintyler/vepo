from discover import discover
from large import graph
from math import prod
from collections import Counter

def hide(T,v,b,d=5):
    labels={}
    rows=[]
    for row in T:
        for m in range(d):
            edges=[]
            for x,j,w in row:
                offset=labels.setdefault(x,len(labels)+1)
                edges.append((x,d*j+(m+offset)%d,w))
            rows.append(edges)
    return rows,{i*d:w for i,w in v.items()},{i*d+m:x for i,x in b.items() for m in range(d)}

def trial(groups,c):
    rows,v,b=hide(*graph(groups))
    got=discover(rows,v,b,work=c)
    assert got is not None
    mass=prod(map(len,groups))
    assert prod(map(len,got.stages))==mass
    original=sum(len(w) for menu in groups for w in menu)
    literal=sum(sum(map(len,menu))*(mass//len(menu)) for menu in groups)
    assert got.storage()<=original,(got,groups)
    c.update(cases=1,output_words=mass,original=original,literal=literal,
             recovered=got.storage(),states=len(rows),edges=sum(map(len,rows)),
             reductions=int(got.storage()<original))
    c['peak']=max(c['peak'],mass)
    assert c['steps']<6000000 and c['scans']<6000000

if __name__=='__main__':
    for g in [('0','1'),('0','10')]:
        c=Counter()
        trial([g]*96,c)
        print(g,c)
