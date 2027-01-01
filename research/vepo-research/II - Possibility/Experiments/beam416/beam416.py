from track416 import *
def improve(ts,curves,best):
    L=Lim()
    items=leaves(ts,curves,L)
    winners=[]
    for w in (1,32,192):
        L=Lim()
        for j,((t,old),c) in enumerate(zip(ts,curves)):
            if t.k not in [4,5,6,7,8,9,11,13,14]:continue
            options=[beam(t,old,c,w,r,L) for r in (False,True)]
            other=items[j][2]
            regrets=[v-u for u,v in zip(c,other)]
            q=min(options)
            if q[:2]<(max(regrets),sum(regrets)):
                s=q[2]
                items[j]=([(j,x) for x in s],c,pathcost(t,old,s))
            print(w,t.k,[v[:2] for v in options])
        rng=Random(416)
        ordered=items.copy()
        for num in range(8):
            if num:rng.shuffle(ordered)
            ans=pack(ordered,L)
            winners.append((check(ts,best,ans),ans[0]))
        print(w,"best",min(winners)[0],dict(L))
    return items,min(winners)
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    best,out=outside(curves,Lim())
    items,(v,order)=improve(ts,curves,best)
    print("witness",json.dumps([ts[i][0].keys[x.bit_length()-1].decode() for i,x in order]))
