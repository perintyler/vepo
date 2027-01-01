from endpoint import *
from graphs import loadgraph,history
from migration_order import Scheduler,Budget
from heapq import heappush,heappop
from collections import defaultdict

def sequence(U,old,new,core,w):
    records=Counter(zip(old,new))
    live={}
    scores={b:0 for b in bits(U)}
    tails=defaultdict(list)
    heads=defaultdict(list)
    w['roots']+=len(old)
    for (a,n),v in records.items():
        if not a:continue
        assert a&n
        w['touch']+=a.bit_count()+n.bit_count()
        assert w['touch']<=1000000
        if not a&(a-1) and not core:scores[a]-=v
        for b in bits(a):tails[b].append((a,n,v))
        for b in bits(n):
            if not core or a!=b:scores[b]+=v
            if not core:heads[b].append((n,v))
        live[a,n]=a
    h=[]
    def update(b,weight):
        scores[b]+=weight
        heappush(h,(scores[b],b))
        w['push']+=1
    for b in scores:update(b,0)
    C=U
    while C:
        while True:
            val,b=heappop(h)
            w['pop']+=1
            if b&C and scores[b]==val:break
        yield C,val,b
        C^=b
        for a,n,v in tails[b]:
            w['touch']+=1
            z=live[a,n]=live[a,n]^b
            if z and not z&(z-1) and (not core or z&n):
                update(z,-v)
            elif not z and core:
                w['touch']+=(n&C).bit_count()
                for other in bits(n&C):update(other,-v)
        for n,v in heads[b]:
            w['touch']+=1
            if n&~C==b:
                w['touch']+=(n&C).bit_count()
                for other in bits(n&C):update(other,-v)
        assert w['touch']<10000000

def check(f,full):
    w=Counter()
    s=Scheduler(list(range(f.n)),f.a,f.b,Budget())
    result={}
    for core in [True,False]:
        z=Counter()
        seq=list(sequence(f.U,f.a,f.b,core,z))
        w.update(z)
        if core:
            C=max(seq,key=lambda a:a[1])[0]
            lower=min(s.forced(C,b)+len(s.pack(C,b)) for b in bits(C))
            result['core']=labels(C)
            result['direct']=max(v for C,v,b in seq)
            result['packed']=lower
            if full:
                for C,v,b in seq:assert (v,b)==min((s.forced(C,j),j) for j in bits(C))
        else:
            cost=0
            peak=0
            for C,v,b in seq:
                cost+=v
                assert f.cost(C^b)==cost
                peak=max(peak,cost)
                expected=s.delta(f.U^C,True)
                assert (v,b)==min((c,j) for j,c in expected.items())
            result['backward']=peak
    w['dense_core']=f.n*(f.n+1)//2*len(set(zip(f.a,f.b)))
    w['dense_back']=s.charge.__self__['deltas']
    assert w['roots']+w['touch']<10000000
    return result,w
if __name__=='__main__':
    for tag in tags+list(history):
        f=Family(tag) if tag in tags else Family(fixture=loadgraph(tag))
        result,w=check(f,tag not in tags)
        print(tag,result,dict(w),round((w['dense_core']+w['dense_back'])/(w['roots']+w['touch']),2),flush=True)
