from face211 import face
from count213 import *
from math import lcm

def fixtures():
    folder=Path(__file__).parent.parent
    curves={t:json.loads(s) for _,t,s in [line.split(" ",2)for line in (folder/'curve215'/'main.log').read_text().splitlines() if line.startswith('graph')]}
    for line in (folder/'toll213'/'data.log').read_text().splitlines():
        if line.startswith('graph'):
            _,t,z=line.split(" ",2)
            n,units,pred,paths,R=json.loads(z)
            rules=[(-int(b).bit_length(),j.bit_length())for b,m in pred.items()for j in bits(m)]
            g=Groups(list(range(len(pred))),rules)
            assert g.pred=={int(b):m for b,m in pred.items()}
            yield t,n,g,R,curves[t]
def optimize(g,gains,w):
    v,on,off,blocks,vis=face(g,gains,w)
    w.charge("flow",vis,20000000)
    assert sum(gains[b.bit_length()-1]for b in bits(on))==v
    assert not any(g.pred[b]&~on for b in bits(on))
    return v,(on,off,tuple(blocks))
def common(g,goals,w):
    on=union(r[0]for r in goals)
    off=union(r[1]for r in goals)
    blocks=set(m for r in goals for m in r[2])
    while not on&off:
        w.charge("joint",len(goals)+len(blocks)+on.bit_count())
        nxt=on|union(g.pred[b]for b in bits(on))|union(m for m in blocks if m&on)
        if nxt==on:return on
        on=nxt
    return None

def menu(g,goals,w):
    types=sorted(set(goals))
    w['types']=len(types)
    if len(types)>200:raise OverflowError('types')
    def dfs(i,groups,k):
        w.charge('dfs',1,200000)
        if i==len(types):return [common(g,z,w)for z in groups]
        for j,G in enumerate(groups):
            H=G+[types[i]]
            if common(g,H,w) is None:continue
            sol=dfs(i+1,groups[:j]+[H]+groups[j+1:],k)
            if sol is not None:return sol
        if len(groups)<k:return dfs(i+1,groups+[[types[i]]],k)
    for k in range(1,len(types)+1):
        sol=dfs(0,[],k)
        if sol is not None:return sol

def at_rank(g,R,n,k):
    T=comb(n,k)
    a=[0]*len(g.ids)
    old=ind=0
    for p,q,c,b,_ in R:
        x=c*(T-comb(n-p.bit_count(),k))
        y=c*(T-comb(n-q.bit_count(),k))
        old+=x
        ind+=min(x,y)
        if b:a[b.bit_length()-1]+=x-y
        else:assert x==y
    return old,a,ind
def cost(x,row):
    return row[0]-sum(row[1][b.bit_length()-1] for b in bits(x))
def evaluate(g,R,n,w):
    rows=[at_rank(g,R,n,k)for k in range(n+1)]
    w.charge("prices",len(R)*len(rows))
    values=[]
    goals=[]
    for row in rows:
        v,r=optimize(g,row[1],w)
        assert cost(r[0],row)==row[0]-v
        values.append(row[0]-v)
        goals.append(r)
    bases=menu(g,goals,w)
    for x in bases:assert not any(g.pred[b]&~x for b in bits(x))
    assert all(min(cost(x,row)for x in bases)==v for row,v in zip(rows,values))
    prior=[]
    den=[comb(n,k) for k in range(n+1)]
    L=lcm(*den)
    for weights,d in [([L//x for x in den],L*(n+1)),([1]*(n+1),1<<n)]:
        gains=[sum(a*b for a,b in zip(col,weights))for col in zip(*(r[1]for r in rows))]
        v,(x,*_)=optimize(g,gains,w)
        val=sum(k*r[0]for k,r in zip(weights,rows))-v
        assert val==sum(cost(x,r)*k for k,r in zip(weights,rows))
        prior.append((x,weights,d,val))
    return rows,values,bases,goals,prior
def runs(seq):
    out=[]
    for i in seq:
        if not out or i!=out[-1][1]+1:out.append([i,i])
        else:out[-1][1]=i
    return out
if __name__=='__main__':
 for t,n,g,R,(premium,u,lower,old,new)in fixtures():
    w=Work()
    rows,v,bases,goals,prior=evaluate(g,R,n,w)
    opt=[x+y for x,y in zip(premium,lower)]
    assert all(opt[k]<=v[k]<=min(old[k],new[k])and lower[k]<=rows[k][2]<=v[k]for k in range(n+1))
    assert all(rows[k][0]==old[k]and cost(g.universe,rows[k])==new[k]for k in range(n+1))
    gap=[Fraction(v[k]-opt[k],comb(n,k))for k in range(n+1)]
    js=[i for i,a in enumerate(gap)if a>0]
    metrics=[]
    for x,weights,d,val in prior:
        def mean(s):return Fraction(sum(a*b for a,b in zip(s,weights)),d)
        best=min(mean(old),mean(new))
        vals=[best,Fraction(val,d),mean(v),mean(opt),mean(lower)]
        metrics.append([x,[round(float(a),5) for a in vals]])
    print(t,n,'starts',len({a for a,*_ in goals}),bases,'positive',runs(js),'peak',gap.index(max(gap)),float(max(gap)),metrics,w,flush=True)
    print('graph',t,json.dumps([v,[r[2]for r in rows],bases,[r[0]for r in goals],[[x,d,val]for x,q,d,val in prior]],separators=(',',':')),flush=True)
