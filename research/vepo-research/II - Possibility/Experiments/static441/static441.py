from binary440 import *
def sweep(t,a,b,O,d,h,L,cache):
    reached={0:1}
    far=-1
    for i in range(min(t.opt.bit_count(),d)+1):
        tables=[]
        for (u,v),row in O.items():
            r,g=inverse([s-u*a[-i-j-1]-v*b[-i-j-1] for j,s in enumerate(row[:d+1-i])])
            tables.append((u,v,r,g))
        new={}
        L.charge("masks",len(reached),200000)
        for x,z in reached.items():
            if x not in cache:
                if len(cache)>=200000:raise OverflowError("cache")
                cache[x]=t.value(t.old^t.opt^x)
            H=cache[x]
            good=-1
            for u,v,r,g in tables:
                L.charge("tests",len(H))
                good&=g[bisect_right(r,(u+v)*h-evaluate(H,u,v))]
                if not good&z:break
            if not good&z:continue
            c=flood(z,good)
            far=max(far,i+c.bit_length()-1)
            if far==d:return far
            L.charge("live",1)
            L.charge("edges",t.opt.bit_count()-i)
            for bit in bits(t.opt^x):new[x|bit]=new.get(x|bit,0)|c
        reached=new
        if not new:break
    return far
def main():
    ts,order,L=load()
    a,b=costs(ts,L)
    out=balanced([per_length(t,L) for n,t in ts.items() if n!=6],L)
    cache={}
    for den in (16,64):
        O={(den-i,i):[evaluate(f,den-i,i) for f in out[::-1]] for i in range(0,den+1)}
        def test(C,h,show=False):
            W=Work()
            far=sweep(ts[6],a,b,C,100,h,W,cache)
            if show:print(den,h,far,dict(W),flush=True)
            return far==100
        lo,hi=751,861
        proposed=758
        while lo+1<hi:
            if test(O,proposed,True):hi=proposed
            else:lo=proposed
            proposed=(lo+hi)//2
        print("bounds",lo+1,hi,dict(L),flush=True)
        if lo>=758:
            chosen=O.copy()
            for p in list(O):
                if len(chosen)<=1:break
                g={key:v for key,v in chosen.items() if key!=p}
                if not test(g,758):chosen=g
            print("sufficient",sorted(chosen))
            assert not test(chosen,758,True)
            break
if __name__=="__main__":main()
