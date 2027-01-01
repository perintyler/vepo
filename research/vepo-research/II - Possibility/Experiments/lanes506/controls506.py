from lanes506 import *
def restrict(pairs,stable,v,i,value):
    p=pairs.copy()
    s=stable|p[i][value]
    p[i]=(set(),set())
    data={}
    for key,z in v.items():
        row=z.copy()
        row[0]+=value*row.pop(1<<i,0)
        data[key]=row
    return p,s,data

def scalar(pairs,stable,v):
    w,u=Work(),Work()
    out={}
    for t,m in models(pairs,stable,v,w):
        g=graph(t,m,w)
        z,rows=scores(t,m,g,v,len(pairs),u)
        out[t.n]=[Fraction(r[0],2<<len(pairs)) for r in rows]
    return out,w,u
def gain(pairs,stable,v,i,base):
    (a,w,u),(b,x,y)=[scalar(*restrict(pairs,stable,v,i,q)) for q in range(2)]
    return {n:[z-(c+d)/2 for z,c,d in zip(base[n],a.get(n,[0]*n),b.get(n,[0]*n))] for n in base},w,u,x,y
def check(i):
    pairs,stable,v=recover()
    base,w,u=scalar(pairs,stable,v)
    assert sum(map(min,base.values()))==Fraction(235302427,1024)
    res=gain(pairs,stable,v,i,base)
    print('continuation only',sum(min(r)-min(a-b for a,b in zip(r,res[0][n])) for n,r in base.items()))
    tot=0
    for q in range(2):
        rows,w1,u1=scalar(*restrict(pairs,stable,v,i,q))
        val=sum(map(min,rows.values()))
        print('conditional',q,val,dict(w1),dict(u1))
        tot+=val
    print('gain',i,sum(map(min,base.values()))-tot/2,dict(w),dict(u))
