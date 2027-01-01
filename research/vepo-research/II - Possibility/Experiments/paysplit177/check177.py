from pay177 import *
skip={('021',0),('604',0),('604',1),('513',0)}
if __name__=='__main__':
    for t,n,s,R in tables():
        if (t,s) in skip:continue
        w=Limits()
        other=ranks(compile_cost(n,R,w),w)
        ans=solve(n,R,Limits())
        assert len(ans)==len(other)==n+1
        assert all(a[:2]==b[:2] for a,b in zip(ans,other))
        print(t,s,len(ans),'agree',flush=True)
