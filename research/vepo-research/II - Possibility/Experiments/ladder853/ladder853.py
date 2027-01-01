from nearest_reduce import reduce_formula,Infeasible
from image_front import signed
from effect_spectrum import Budget
from repair_rules import valid,labels,toggle
from collections import defaultdict
from donors837 import cases,json,Path
from itertools import groupby
E=Path(__file__).parent

def blocks(x,y,F,obs,w):
    _,_,fixed,rep=reduce_formula(F,set(x),w)
    groups=defaultdict(set)
    for i,j in rep.items():groups[abs(j)].add(i)
    def pins(s):
        return reduce_formula(set(F)|signed(obs,labels(s,obs)),set(s),w)[2]
    X,Y=pins(x),pins(y)
    change=set(map(abs,X&{-i for i in Y}))
    bound=max([len(g) for g in groups.values() if g&change]+[0])
    return list(groups.values()),bound,change

def order(s,t,F,groups,w):
    assert valid(s,F) and valid(t,F)
    now=s
    rem={i for i in s if s[i]!=t[i]}
    assert all(g<=rem or g.isdisjoint(rem) for g in groups)
    left=sorted((g for g in groups if g<=rem),key=min)
    assert set().union(*left)==rem
    incident=defaultdict(list)
    cost=sum(map(len,F))
    for c in F:
        for j in c:incident[abs(j)].append(c)
    steps=[]
    while left:
        for g in left:
            w.charge('trial',len(s))
            rows=[r for i in g for r in incident[i]]
            w.charge('local',sum(map(len,rows)))
            cand=toggle(now,g)
            if valid(cand,rows):
                steps.append(sorted(g))
                w.charge('verify',cost)
                assert valid(cand,F)
                now=cand
                left.remove(g)
                break
        else:return None
    assert now==t
    return steps

def records():
    old={(r['key'],r['tag']):r['physical'] for r in map(json.loads,(E.parent/'runs850/main.log').read_text().splitlines())}
    for k,g in groupby(cases(),lambda r:r[0]):
        (_,_,args),(_,_,new)=g
        x,B,F,D,K=args
        y=new[0]
        obs={i:q for i,(_,q,c) in enumerate(K)}
        d=sum(old[k,'base']['pair'])
        for tag,H in [('base',B),('provider',F)]:
            z=old[k,tag]
            assert z['front']==[[i,d-i] for i in range(d+1)]
            A,C,L,R=[{i:i in ids for i in x} for ids in z['bits']]
            assert L==R and labels(A,obs)==labels(x,obs) and labels(C,obs)==labels(y,obs)
            assert valid(A,B) and valid(C,B) and valid(L,H)
            assert sum(A[i]!=C[i] for i in x)==d==sum(z['pair'])
            yield k,tag,x,y,obs,H,d,A,L,C

def trial(x,y,obs,H,d,A,L,C,r,w):
    groups,bound,change=blocks(x,y,H,obs,w)
    r.update(lower=bound,opposite=len(change),sizes=sorted(len(g) for g in groups if len(g)>1),
             ends=[valid(s,H) for s in [A,C]],mid=valid(L,H))
    if not all(r['ends']):return
    for name,s,t in [('before',A,L),('after',L,C),('direct',A,C)]:
        steps=order(s,t,H,groups,w)
        if steps is not None:
            r[name]=steps
            if name=='direct':
                assert sum(map(len,steps))==d
                r['peak']=max(map(len,steps))
                assert bound<=r['peak']

if __name__=='__main__':
    for k,tag,*args in records():
        w=Budget()
        r=dict(key=k,tag=tag,d=args[4],work=w)
        try:trial(*args,r,w)
        except (Infeasible,OverflowError) as e:r['unknown']=str(e)
        print(json.dumps(r,sort_keys=True),flush=True)
