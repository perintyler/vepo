from fixed252 import *

def weighted(add,z,L,R,order,A,w):
    graphs=[Graph(S,A,True,[i for t,i in order if s==t],w)for s,S in enumerate((L,R))]
    counts=[g.score([[0]*12]*len(A))for g in graphs]
    ix={v:i for i,v in enumerate(order)}
    @lru_cache(50000)
    def advance(t,r):
        s,i=order[t]
        h,ch=graphs[s].nodes[r]
        assert h>=0 and ix[s,h]<=t
        if h==i:return ((r,1),)
        total=Counter()
        for k,c in ch:
            vals=advance(t,c)
            w.charge('advance',len(vals))
            for d,m in vals:total[d]+=m
        w.charge('skip_slots',len(total),1500000)
        return tuple(total.items())
    @lru_cache(50000)
    def trans(r,z):
        t=add.top(z)
        s,i=order[t]
        out=Counter()
        for q,m in advance(t,r):
            for k,j in graphs[s].nodes[q][1]:
                w.charge('arcs',1)
                y=add.step(z,t,k)
                if y<=0:out[0,y]+=m*counts[s][j][1]
                else:out[j,y]+=m
        w.charge('trans_slots',len(out),1000000)
        return tuple(out.items())
    @lru_cache(None)
    def solve(a,b,z):
        w.charge('join',1,200000)
        if z<=0:return ((-z,counts[0][a][1]*counts[1][b][1]),)
        side,i=order[add.top(z)]
        total=Counter()
        for (j,y),m in trans((a,b)[side],z):
            vals=solve(a,j,y)if side else solve(j,b,y)
            w.charge('join_rows',len(vals))
            for val,num in vals:total[val]+=num*m
        w.charge('hist_slots',len(total),2000000)
        return tuple(sorted(total.items()))
    ans=dict(solve(graphs[0].root,graphs[1].root,z))
    assert sum(ans.values())==prod(t[g.root][1]for t,g in zip(counts,graphs))
    return ans

if __name__=='__main__':
    S,A,L,R=inputs252()
    orders=[fill(S,A)[0],sorted(range(len(S)),key=lambda j:-len(A[j]))]
    order=[(s,i)for i in orders[int(sys.argv[1])]for s in range(2)]
    w=Work()
    try:
        add,z=diagram(S,A,L,R,order,w,{20,21,22,45,46},20)
        print('diagram',z,w,flush=True)
        print('result',weighted(add,z,L,R,order,A,w))
    except OverflowError as e:print('cap',e)
    finally:print(w)
