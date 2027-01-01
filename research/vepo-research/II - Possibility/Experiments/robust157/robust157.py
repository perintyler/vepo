from diagnose156 import *
from atomic_groups import Groups
folder=Path(__file__).parent
def instances():
    A=json.loads((folder.parent/'atomic148'/'cached.json').read_bytes())
    Z={line.split()[0]:line.split(None,3)[1:] for line in (E/'fourth.log').read_text().splitlines() if not line.startswith('residual')}
    it=iter(weighted_cases(False))
    for t,g,f,r in graphs145():
        groups=Groups(r['paths'],r['rules'])
        assert groups.units==r['groups'] and groups.pred==g.pred
        G=[g]
        opt=[]
        starts=[]
        def append(order,objective):
            q=[1<<j for j in groups.repair(order)]
            z=curve(G[-1],q)
            assert (max(z),sum(z))==tuple(objective)
            opt.append(q)
        rec=A[t]
        append(rec['plan']['order'],[rec['plan']['upper'],rec['total']])
        for key in [t+'-client',t+'-log']:
            name,v,h,row,_,T=next(it)
            assert name==key
            G.append(v)
            if key in Z:
                p,c,u=Z[key]
                append(json.loads(u),[int(p),int(c)])
            else:append(row['solver']['plan']['order'],row['exact'])
            starts.extend([[1<<j for j in d['order']] for d in row['starts']])
        peaks=tuple(max(curve(v,q)) for v,q in zip(G,opt))
        yield t,G,r,peaks,opt+starts
def diff(G,P,q):
    assert G[0].legal(q) and len(q)==G[0].n
    Z=[curve(g,q) for g in G]
    d=tuple(max(z)-p for z,p in zip(Z,P))
    assert min(d)>=0
    return max(d),d,any(x==P for x in zip(*Z))
def dp(G,r,P):
    g=G[0]
    val={0:0}
    parent={}
    arcs=0
    fringe={0}
    for _ in range(g.n):
        nxt={}
        for x in fringe:
            for j in bits(g.U^x):
                if g.pred[j]&~x:continue
                arcs+=1
                y=x|j
                if y not in nxt or nxt[y]>val[x]:
                    nxt[y]=val[x]
                    parent[y]=x
        for y,c in nxt.items():
            val[y]=max(c,max(v.cost(y)-p for v,p in zip(G,P)))
        fringe=nxt
    assert len(val)==r['valid'] and arcs<40000000
    q=[]
    x=g.U
    while x:
        q.append(x^parent[x])
        x=parent[x]
    q.reverse()
    assert diff(G,P,q)[0]==val[g.U]
    return val[g.U],arcs,q
def run():
    for t,G,r,P,opts in instances():
        D=[diff(G,P,q) for q in opts]
        best,i=min((d,j) for j,d in enumerate(D))
        out=[]
        if r['valid']<=150000:
            assert all(r['valid']*(len(v.old)+len(v.new))<=40000000 for v in G)
            z,k,q=dp(G,r,P)
            assert z<=best[0]
            out=[z,k,diff(G,P,q)[1]]
        print(t,P,[d[0] for d in D[:3]],i,best,'aligned',sum(d[2] for d in D if not d[0]),out,flush=True)
if __name__=='__main__':run()
