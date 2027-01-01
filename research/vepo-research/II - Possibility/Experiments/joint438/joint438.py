from window438 import *
def main():
    ts,order,L=load()
    W=Work()
    U=balanced([per_length(t,L) for t in ts.values()],W)
    a,b=[h[0][0] for h in U],[h[-1][1] for h in U]
    x=get("chain437")
    assert sorted(x)==sorted(order)
    winners=[]
    for j in range(2):
        T=Work()
        ss={n:Score(t,T) for n,t in ts.items()}
        score,h,x=optimize(ss,x,[],a,b,T,772)
        counts=Counter(map(len,x[550:620]))
        ns=sorted(set(counts)-{6})
        packs=[[19,27,30]]+[[n] for n in ns]
        small=[n for n in ns if counts[n]<=2]
        Random(438+j).shuffle(small)
        packs.extend(small[i:i+4] for i in range(0,len(small),4))
        for group in packs:
            try:z=window(ss,a,b,x,550,620,{6,*group},T,h)
            except OverflowError as e:
                print("cap",group,str(e),flush=True)
                if str(e) in ["edges","masks","terms"]:break
                continue
            now,g,x=optimize(ss,z,[],a,b,T,h)
            assert now<=score and sorted(x)==sorted(order)
            if g<h:
                print(j,group,h,g,dict(T),flush=True)
                winners.append(x)
            score,h=now,g
        print("wave",j,h,dict(T),flush=True)
    for order in winners+[x]:
        V=prefixes(ts,order,L)
        compare(V,U)
    assert sum(1<<(10*max(z[0][0]-u,z[-1][1]-v)) for z,u,v in zip(V,a,b))==score
    print("witness",json.dumps([s.decode() for s in x]))
if __name__=="__main__":main()
