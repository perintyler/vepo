from region671 import *
from random import Random
from itertools import product

def known():
    for l in Path(__file__).with_name("main.log").read_text().splitlines():
        if l.startswith("data "):
            p,j,R,G,docs=json.loads(l[5:])
            yield (tuple(p),j),(set(R),set(map(tuple,G)),[(set(s),w) for s,w in docs])
def plans(x,rows,D,K):
    ix=LiftFront(x,rows,D,K)
    ans={}
    for c,plan in ix.plans.items():
        assert plan.count<=512
        ans[c]={ix.mask(c,k) for k in range(plan.count)}
        assert len(ans[c])==plan.count
    return ans
def whole(x,free,rows):
    return all(any(-i in r or (abs(i) not in free and holds(x,i)) for i in r) for r in rows)
def truth(x,free,r):
    if any(-i in r or (abs(i) not in free and not holds(x,i)) for i in r):return None
    return frozenset(i for i in r if abs(i) in free)
def check(p,j,V,B,T,D,x,r,K,doc):
    R,G,docs=doc
    answer=plans(x,B|T,D,K)
    assert answer
    tally=[]
    for k,(free,ids) in enumerate(docs):
        assert not free&R and whole(x,free,G)
        witnesses=[q for path,q,n in K] if k==1 else list(D.values())
        if k:
            assert {i for i,t in ids}==free
            for i,t in ids:
                pair=witnesses[t]
                assert len(truth(x,free,pair))==1 and {abs(a) for a in truth(x,free,pair)}=={i}
                assert not {abs(a) for a in pair}&R
        for c,masks in answer.items():
            for z in masks:
                assert z<=R
                y=toggle(x,z)
                assert whole(y,free,B|T)
                assert all(truth(x,free,row)==truth(y,free,row) for row in D.values())
                change=[]
                for path,row,n in K:
                    old,new=truth(x,free,row),truth(y,free,row)
                    if old!=new:
                        assert not old and not new
                        change.append((path,n))
                assert c==(len({path for path,n in change}),sum(n for path,n in change),len(z))
        rev=toggle(x,free)
        assert plans(rev,B|T,D,K)==answer
        tally.append([len(free),len(labels(x,D)^labels(rev,D)),sum(truth(x,free,row)!=truth(x,set(),row) for path,row,n in K)])
    print('checked',p,j,len(answer),tally)
if __name__=='__main__':
    data=dict(known())
    groups={p:[(path,(r,g),n) for path,t,r,g,n in chunks] for p,chunks in records()}
    for a in samples():check(*a,groups[a[0]],data[a[:2]])
