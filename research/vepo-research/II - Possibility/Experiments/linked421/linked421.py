from bucket421 import *

def linked(ds,opt,rest,depth,h,L):
    edges=list(map(adjacent,ds))
    z={(0,)*len(ds):1}
    layers=[]
    furthest=0
    for j in range(depth+1):
        levels,m=inverse([v-opt[-1-j-k] for k,v in enumerate(rest[::-1][:depth-j+1])])
        new=defaultdict(int)
        live={}
        for q,seed in z.items():
            L.add("consider",1)
            cost=0
            possible=(1<<(depth+1-j))-1
            for x,d in zip(q,ds):
                b,v=d[x]
                cost+=v
                possible&=b>>(j-x.bit_count())
            if not seed&possible:continue
            good=m[bisect_right(levels,h-cost)]&possible
            s=flood(seed,good)
            if not s:continue
            live[q]=s
            L.add("retained",1)
            if L["retained"]>150000:raise OverflowError
            furthest=max(furthest,j+s.bit_length()-1)
            if furthest==depth:return furthest,layers+[live]
            for i,x in enumerate(q):
                nxt=edges[i][x]
                L.add("edges",len(nxt))
                for y in nxt:
                    new[q[:i]+(y,)+q[i+1:]]|=s
                if len(new)>350000:raise OverflowError
        layers.append(live)
        if not new:break
        z=new
    return furthest,layers

def assess(ts,curves,opt,out,lengths,h,depth):
    ids=[group(ts,k) for k in lengths]
    rest=outside_only(curves,ids)
    ds=[reverse_slice(*ts[i],opt,out[i],depth,h,Lim()) for i in ids]
    L=Lim()
    try:
        ans,_=linked(ds,opt,rest,depth,h,L)
    except OverflowError:
        print("guard",lengths,h,dict(L))
        return
    print(lengths,h,ans,dict(L))
    return ans
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    for g in [(5,6),(6,7),(5,6,7)]:
        assess(ts,curves,opt,out,g,270,65)
