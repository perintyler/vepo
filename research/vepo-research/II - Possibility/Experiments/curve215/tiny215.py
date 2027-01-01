from packed215 import *
rng=Random(215)
tested=0
for t in range(96):
    n=rng.randrange(1,8)
    k=rng.randrange(1,8)
    g=Groups(list(range(k)),[(-i,j)for i in range(1,k+1)for j in range(1,i)if not rng.randrange(4)])
    R=[(rng.getrandbits(n),rng.getrandbits(n),rng.randrange(5),b,g.pred[b])for b in g.pred]
    w=Work()
    O,E=vertices(R,w)
    v,u=curves(n,O,E,w)
    a=[0]*(n+1)
    p=a.copy()
    legal=[x for x in range(1<<k)if not any(g.pred[b]&~x for b in bits(x))]
    for m in range(1<<n):
        base=sum(c for i,j,c,*_ in R if i&m and j&m)
        r=min(sum(c for i,j,c,b,_ in R if m&(j if b&x else i))for x in legal)-base
        a[m.bit_count()]+=r
        p[m.bit_count()]+=int(r>0)
        tested+=1
    assert (v,u)==(a,p)
print("tested",tested)
for s in Path(__file__).with_name("main.log").read_text().splitlines():
    if not s.startswith("graph"):continue
    _,t,z=s.split(" ",2)
    v,u,ind,old,new=json.loads(z)
    n=len(v)-1
    def at(k):
        count=comb(n,k)
        return k,*(round(a/count,3)for a in [ind[k],v[k],min(old[k],new[k])-ind[k]-v[k]])
    peak=max(range(n+1),key=lambda k:Fraction(v[k],comb(n,k)))
    sure=[i for i,x in enumerate(u)if x==comb(n,i)]
    print(t,"sure",len(sure),min(sure,default=-1),max(sure,default=-1),"positive",max([i for i,x in enumerate(u)if x],default=-1),"fair no",Fraction((1<<n)-sum(u),1<<n),at(1),at(peak),at(n))
