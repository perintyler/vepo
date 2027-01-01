from pathlib import Path
from collections import Counter
import itertools,sys,json,copy,math
from chain import gather,path
from fractions import Fraction
def audit(file):
    obj=json.loads(Path(file).read_bytes())
    m=obj['meta']
    count=Counter()
    hist=Counter()
    schedules=[]
    for t,c in enumerate(obj['trace']):
        loss=set(c['loss'])
        A=[i for i,k in enumerate(m['bases']) if loss.isdisjoint([k,m['tree']]+[m['layers'][0][x] for x in m['edits'][i]])]
        L=len(A)
        f=len(set(m['layers'][0])&loss)
        U=4*(5-L)
        cert=5 if not L else 5-L+(max(L,U,f+1) if m['blob'] in loss else 5*L+max(U,f+1))
        count['opt']+=cert
        z={k:v['chunks'][0] for k,v in c['result'].items()}
        schedules.append({k:[(e['row'],e['x']) for e in v['tape']] for k,v in z.items()})
        for k,v in z.items():
            p=v['positions']
            assert p>=cert
            if k=='forecast':assert p<=cert+3
            count[k]+=p
            count[k+' scans']+=v.get('candidates',0)
            hist[k,p-cert]+=1
        count['changed']+=int(schedules[-1]['forecast']!=schedules[-1]['seek'])
    print('native',count,hist)
    return schedules
assert audit(sys.argv[1])==audit(sys.argv[2])
obj=json.loads(Path(sys.argv[1]).read_bytes())
m=obj['meta']
idx=list(range(5))
steps=Counter()
cost=Counter()
P=list(itertools.permutations(idx))
for t,c in enumerate(obj['trace']):
    loss=set(c['loss'])
    A=[i for i,k in enumerate(m['bases']) if loss.isdisjoint([k,m['tree']]+[m['layers'][0][x] for x in m['edits'][i]])]
    L=len(A)
    f=len(set(m['layers'][0])&loss)
    U=4*(5-L)
    cert=5 if not L else 5-L+(max(L,U,f+1) if m['blob'] in loss else 5*L+max(U,f+1))
    oracle={(pin,path(x,1)):dict(report=dict(results=[v]),tx=0,rx=0,parses=0) for x,e in enumerate(c['observed'][:21]) for pin,v in zip(m['pins'],e['report']['results'])}
    def ask(ids,names):
        steps['probes']+=1
        assert steps.total()<=4000000
        return oracle[ids[0],names[0]]
    excess=Counter()
    H=Fraction(6,6-L)-Fraction(1,math.comb(5,L))
    for order in P:
        fn,z=gather(**m,ask=ask,group=order,mode='chain')
        steps['orders']+=1
        g=sum(all(v<=w for v,w in zip(bits,bits[1:])) for j,i in enumerate(order) if i in A for bits in [[int(r in A) for r in order[j+1:]]])
        d=z['positions']-cert
        assert 0<=d<=L-g,(t,order,d,L,g)
        excess[d]+=1
        cost['positions']+=z['positions']
        cost['scores']+=g
        cost['candidates']+=z.get('candidates',0)
        for x in range(21):
            for i in idx:assert fn(i,[x])==oracle[m['pins'][i],path(x,1)]['report']['results'][0]
            steps['checks']+=len(idx)
    E=Fraction(sum(excess.elements()),len(P))
    assert E<=L-H
    if t in (5,6,8,12,20):
        assert E==L-H
        print('intact hidden',t,excess,'expected excess',E)
assert steps.total()<=4000000
print(steps,cost,'mean total',Fraction(cost['positions'],len(P)))
