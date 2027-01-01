from count429 import *
from spelling_cost import bits
from math import inf
from itertools import accumulate

def pay(p,x):return sum(p[b] for b in bits(x))
def priced(t,j,w,p,L):
    result=[inf]*(t.opt.bit_count()+1)
    for terms in t.roots:
        u=[w*t.mass[0][j]]
        rest=t.opt
        fixed=0
        for mask,values in terms:
            rest^=mask
            if not mask:
                fixed+=w*values[0][-j][j]
                continue
            row=[inf]*(mask.bit_count()+1)
            L.charge("rows",len(values))
            for x,H in values.items():
                y=(x^t.old)&mask
                k=y.bit_count()
                row[k]=min(row[k],w*H[-j][j]+pay(p,y))
            u=convolve(u,row,L)
        if rest:u=convolve(u,list(accumulate(sorted(p[b] for b in bits(rest)),initial=0)),L)
        result=[min(x+fixed,y) for x,y in zip(u,result,strict=True)]
    if not t.fixed:
        y=t.opt&t.old
        result[y.bit_count()]=min(result[y.bit_count()],pay(p,y))
    return result
def metrics(t):
    def pair(q):
        h=t.value(q)
        return h[0][0],h[-1][1]
    a=t.old
    b=t.old^t.opt
    r,s=pair(a),pair(b)
    pos={}
    marg={}
    for x in bits(t.opt):
        pos[x]=tuple(z*(t.n-1)*(-1 if x&a else 1) for z in t.weight(x))
        marg[x]=tuple(i-j+k-l for i,j,k,l in zip(pair(a^x),r,s,pair(b^x)))
    return pos,marg
def joint(t,r,u,v,L):
    p={x:v*b-u*a for x,(a,b) in r.items()}
    f=priced(t,0,4*u,p,L)
    g=priced(t,1,4*v,{x:-z for x,z in p.items()},L)
    return list(map(sum,zip(f,g,strict=True)))
def asdouble(r):return {x:(2*a,2*b) for x,(a,b) in r.items()}
def main():
    ts,order,L=load()
    a,b=scan(endpoints(ts,L),L)
    ms=[metrics(t) for t in ts.values()]
    print("init",dict(L))
    for key in [0,1]:
        W=Work()
        peaks=[]
        for v in range(1,16):
            u=16-v
            rows=[joint(t,m if key else asdouble(p),u,v,W) for t,(p,m) in zip(ts.values(),ms)]
            vals=product_min(rows,W)
            gaps=[Fraction(q,64)-Fraction(u*x+v*y,16) for q,x,y in zip(vals,a,b,strict=True)]
            assert gaps[0]==gaps[-1]==0
            peaks.append(max((h,i,v) for i,h in enumerate(gaps)))
        print(key,"peaks",peaks,"best",max(peaks),dict(W))
if __name__=="__main__":main()
