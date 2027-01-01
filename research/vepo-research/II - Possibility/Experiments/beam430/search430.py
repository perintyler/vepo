from count429 import *
from spelling_cost import bits
from heapq import nsmallest
class Score:
    def __init__(self,t,L):
        self.t=t
        self.L=L
        self.all=list(bits(t.opt))
        self.m=(1<<len(self.all))-1
        self.names={i:s for s,i in t.bits.items()}
        self.cache={}
        self.count=sum(map(len,t.roots))
    def cost(self,x):
        r=self.cache.get(x)
        if r is None:
            self.L.charge("masks",1,200000)
            self.L.charge("terms",self.count)
            t=self.t
            d=t.old^sum(self.all[b.bit_length()-1] for b in bits(x))
            if not d:r=(0,0)
            else:
                a,b=t.mass[0]
                f,g=10**18,10**18
                for terms in t.roots:
                    u,v=a,b
                    for m,V in terms:
                        h=V[d&m]
                        u+=h[0][0]
                        v+=h[-1][1]
                    f,g=min(f,u),min(g,v)
                r=(f,g)
            self.cache[x]=r
        return r

def search(ts,a,b,w,rev,L):
    group=[]
    names={}
    offset=0
    base=[0,0]
    for t in ts.values():
        s=Score(t,L)
        for i,q in enumerate(s.all):names[1<<(i+offset)]=s.names[q]
        u,v=s.cost(s.m if rev else 0)
        base[0]+=u
        base[1]+=v
        if s.m:group.append((s,offset))
        offset+=len(s.all)
    n=offset
    opt=(1<<n)-1
    assert [a[n if rev else 0],b[n if rev else 0]]==base
    layer={opt if rev else 0:(0,0,*base,())}
    for depth in range(n):
        k=n-depth-1 if rev else depth+1
        todo={}
        L.charge("moves",len(layer)*(n-depth))
        for x,(peak,acc,u,v,path) in layer.items():
            for s,j in group:
                y=(x>>j)&s.m
                z=y if rev else y^s.m
                if not z:continue
                c,d=s.cost(y)
                p,q=u-c-a[k],v-d-b[k]
                for bit in bits(z):
                    m=x^(bit<<j)
                    if (prev:=todo.get(m)) and prev[:2]<=(peak,acc):continue
                    f,g=s.cost(y^bit)
                    h=max(p+f,q+g)
                    assert min(p+f,q+g)>=0
                    todo[m]=(peak,acc,h,p+f+a[k],q+g+b[k],x)
        L.charge("unique",len(todo))
        def key(m):
            peak,acc,h,_,_,_=todo[m]
            return max(peak,h),h,acc,m
        take=nsmallest(w,todo,key=key)
        new={}
        for m in take:
            peak,acc,h,u,v,x=todo[m]
            new[m]=(max(peak,h),acc+h,u,v,layer[x][4]+(names[x^m],))
        layer=new
    peak,acc,u,v,path=next(iter(layer.values()))
    return peak,acc,list(reversed(path) if rev else path)

def main():
    ts,order,L=load()
    rows=endpoints(ts,L)
    a,b=[product_min([[p[i] for p in row] for row in rows],L) for i in range(2)]
    best=None
    for w in [1,16,64]:
        for rev in [True,False]:
            W=Work()
            try:
                item=search(ts,a,b,w,rev,W)
            except OverflowError as e:
                print("cap",w,rev,e,dict(W),flush=True)
                continue
            print("candidate",w,rev,item[:2],dict(W),flush=True)
            if best is None or best>item:
                best=item
                print("witness",json.dumps([s.decode() for s in item[2]]),flush=True)
    assert sorted(best[2])==sorted(order)
    V=prefixes(ts,best[2],L)
    gaps=[max(h[0][0]-x,h[-1][1]-y) for h,x,y in zip(V,a,b,strict=True)]
    assert (max(gaps),sum(gaps))==best[:2]
    W=Work()
    U=balanced([per_length(t,L) for t in ts.values()],W)
    print("work",dict(L),dict(W))
    compare(V,U)
if __name__=="__main__":main()
