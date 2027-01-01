from mass373 import *
from bucket374 import protected
def compute(order,R,Q,w):
    order=[v for v in order if v not in Q]+[v for v in order if v in Q]
    assert Q<=set(order) and len(Q)<=16
    base,f,edges=protected(set(order),R,order,Q,w)
    ans={}
    for vals in product([False,True],repeat=len(Q)):
        S=frozenset(v for v,b in zip(sorted(Q),vals)if b)
        n=base
        for x,i in edges:
            w.charge('roots',1)
            while i:
                w.charge('hops',1)
                j,a,b=f.nodes[i]
                assert order[j]in Q
                d,i=b if order[j]in S else a
                x*=d
            n*=x
        if n:ans[S]=n
    return ans
def attempt(order,R,Q,cost,t=0):
    w=Work()
    cost.charge('calls',1,44)
    failed=None
    try:ans=compute(order,R,Q,w)
    except OverflowError as e:failed=str(e)
    cost.charge('apply',w['apply'])
    cost.update({k:w[k]for k in ['hops','roots','remove','nodes']})
    print("attempt",cost['calls'],t,len(Q),w['apply'],w['peak'],w['hops'],failed,flush=True)
    if failed is None:return ans
    if t>=2 or not Q:return None
    v=next(i for i in order if i in Q)
    result={}
    for sign in (-1,1):
        C=[tuple(x for x in c if x!=-sign*v)for c in R if sign*v not in c]
        if ()in C:continue
        D=attempt([i for i in order if i!=v],C,Q-{v},cost,t+1)
        if D is None:return None
        for state,n in D.items():result[state|({v}if sign>0 else set())]=n
    return result
def run():
    P=classify();rep,R=prior()
    Q={rep[v]for v in P}
    assert len(Q)==4
    costs=Work();counts=Counter();missing=[]
    sizes=json.loads(DIRECTORY.read_bytes())
    for j,(row,fixed,clauses,order)in enumerate(partition(set(rep.values()),R,Work())):
        assert Q<=set(order)|set(map(abs,fixed))
        mass=attempt(order,clauses,Q&set(order),costs)
        if mass is None:
            missing.append(j);continue
        assert sum(mass.values())==sizes[j]
        for state,n in mass.items():
            code=sum(1<<k for k,v in enumerate(P)if rep[v]in state|fixed)
            counts[code]+=n
        print("leaf",j,len(mass),flush=True)
    print("work",costs,"missing",missing)
    if missing:return
    N=sum(counts.values()); assert N==sum(sizes)
    h=sum(m*m for m in counts.values())
    print('distribution',len(counts),sorted((k,round(m/N,10))for k,m in counts.items()))
    print('fraction',(N*N-h)/(N*N))
    print("counts",json.dumps(counts,sort_keys=True))
    print('histogram',N,h-N,N*N-h)
if __name__=='__main__':run()
