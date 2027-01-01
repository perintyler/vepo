from undo419 import *

def weave(ts,opt,out,order,h,depth,lengths):
    ids=[next(i for i,(t,old) in enumerate(ts) if t.k==k) for k in lengths]
    tail=order[-depth:][::-1]
    free=[sum(b for i,b in tail if i==j) for j in ids]
    other=[(i,b) for i,b in tail if i not in ids]
    outside=[opt[-1]-sum(ts[i][0].choose(ts[i][1]^ts[i][0].opt)[0] for i in ids)]
    states=[old^t.opt for t,old in ts]
    for i,b in other:
        x=states[i]
        t=ts[i][0]
        states[i]^=b
        outside.append(outside[-1]+t.choose(x^b)[0]-t.choose(x)[0])
    A,B=[reverse_slice(*ts[i],opt,out[i],depth,h,Lim()) for i in ids]
    print("sizes",h,depth,lengths,[v.bit_count() for v in free],len(A),len(B))
    D={}
    z={(0,0):1}
    L=Lim()
    for j in range(1+sum(v.bit_count() for v in free)):
        a,m=inverse([v-opt[-1-j-k] for k,v in enumerate(outside)])
        new=defaultdict(int)
        for (x,y),seed in z.items():
            L.add("pairs",1)
            if L["pairs"]>150000:raise OverflowError
            good=m[bisect_right(a,h-A[x][1]-B[y][1])]
            s=flood(seed,good)
            if not s:continue
            D[x,y]=s
            for bit in onebits(free[0]^x):
                if x^bit in A:new[x^bit,y]|=s
            for bit in onebits(free[1]^y):
                if y^bit in B:new[x,y^bit]|=s
        z=new
        if not z:break
    print("cost",dict(L),len(D),max((x.bit_count()+y.bit_count()+z.bit_length()-1 for (x,y),z in D.items()),default=-1))
    x,y=free
    j=len(other)
    if not D.get((x,y),0)>>j:return None
    q=order[:-depth]
    while x or y or j:
        if j and D[x,y]>>(j-1)&1:
            j-=1
            q.append(other[j])
        else:
            b=next((b for b in onebits(x) if D.get((x^b,y),0)>>j&1),0)
            if b:x^=b;q.append((ids[0],b))
            else:
                b=next(b for b in onebits(y) if D.get((x,y^b),0)>>j&1)
                y^=b
                q.append((ids[1],b))
    assert sorted(q)==sorted(order)
    return q

def run(ts,opt,out):
    q=saved(ts)
    print("start",score(ts,opt,q))
    for h in (270,280,290,300,306):
        s=weave(ts,opt,out,q,h,100,[5,7])
        if s:
            print("achieved",score(ts,opt,s))
            return s

if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    order=run(ts,opt,out)
    if order:print("order",json.dumps([ts[i][0].keys[b.bit_length()-1].decode() for i,b in order]))
