from pack483 import *

def conflicts(I,L):
    V={1<<i:t for i,t in enumerate(I)}
    R=[(k,n,w,m,x) for k,(p,n,w,z,a) in V.items() for m,x in a]
    L.charge("pairs",len(R)**2)
    bad=dict.fromkeys(V,0)
    triple={k:Counter() for k in V}
    one=[set() for a in R]
    for i,(k,n,w,m,x) in enumerate(R):
        for j in range(i):
            h,u,t,f,y=R[j]
            if u==n or (x^y)&m&f:continue
            if t+w>2:
                bad[h]|=k
                bad[k]|=h
            else:
                one[i].add(j)
                one[j].add(i)
    for i,A in enumerate(one):
        k=R[i][0]
        for j in A:
            if j>=i:continue
            h=R[j][0]
            L.charge("intersection",min(len(A),len(one[j])))
            mix=0
            for q in A&one[j]:mix|=R[q][0]
            if mix:
                triple[k][h]|=mix
                triple[h][k]|=mix
    return V,bad,triple

def solve(items,L,verbose=False,T=-1):
    I=sorted(items,reverse=True)
    V,bad,triple=conflicts(I,L)
    if verbose:print("conflicts",len(I),sum(x.bit_count() for x in bad.values())//2,sum(x.bit_count() for r in triple.values() for x in r.values())//6,flush=True)
    price={k:t[0] for k,t in V.items()}
    # One fixed representative cube per item.
    rows={k:(n,w,*a[0]) for k,(p,n,w,z,a) in V.items()}
    adj={k:sum(i for i,r in rows.items() if possible(r,s)) for k,s in rows.items()}
    def color(P,B):
        p=P
        L.charge("color",p.bit_count())
        z=0
        while p:
            z+=price[p&-p]
            a=p
            while a:
                u=a&-a
                p^=u
                a&=p&B[u]
        return z
    def two(P):
        p=P
        L.charge("two",p.bit_count())
        z=0
        while p:
            a=p
            v=t=0
            while a:
                u=a&-a
                p^=u
                if rows[u][1]==2:t=max(t,price[u])
                elif not v:v=price[u]
                elif v>0:v=-v-price[u]
                a&=p&adj[u]
            z+=max(abs(v),t)
        return z
    units=sum(i for i,r in rows.items() if r[1]==1)
    best=T
    win=0
    def search(P,B,cost,S):
        nonlocal best,win
        L.charge("nodes",1,200000)
        if not P:
            if cost>best:
                best,win=cost,S
                if verbose:print('gain',best,L['nodes'],flush=True)
            return
        if cost+color(P,B)<=best or cost+two(P)<=best:return
        choose=P&units or P
        u=choose&-choose
        p=P^u
        q=p&~B[u]
        L.charge("copy",q.bit_count())
        child={i:B[i]|triple[u][i] for i in bits(q)} if u&units else B
        search(q,child,cost+price[u],S|u)
        search(p,B,cost,S)
    search(sum(V),bad,0,0)
    return best,[V[k] for k in bits(win)]

if __name__=='__main__':
    W,A,L=Work(),Work(),Work()
    F,curves=run(sys.argv[1],2,W,A,L)
    base={n:r[0][0] for n,r in curves.items()}
    slack,items=dual(F,base,L)
    try:
        for T in [1400,1300,1250,1200,-1]:
            z,sol=solve(items,L,True,T)
            print("bound",T,slack,z,len(sol),L["nodes"],[(p,n,w,k) for p,n,w,k,a in sol],flush=True)
            if z>T:break
    except OverflowError as e:print("cap",str(e))
    finally:print(dict(L))

