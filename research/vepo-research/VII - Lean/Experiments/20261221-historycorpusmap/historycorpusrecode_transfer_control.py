"""Compare recodings directly using fixed labels on original cuts."""
from historycorpusrecode_demand_control import feasible
from itertools import product


def merges(ts,f,r):
    active={x for t in ts for x,b in t if b}
    items={x for t in ts for x,b in t}
    return all(f[x]!=f[y] or r[x]==r[y] for x,y in product(active,items))


def run(where,build=False):
    xs=list(product(range(3),[False,True]))
    fs=list(product(range(2),repeat=3))
    ok=miss=0
    for t,n in product(product(xs,repeat=3),[2,3,4]):
        ts=[t]
        cap=(1,1,(1,1))
        answers={f:feasible(ts,f,n,cap) for f in fs}
        for f,r in product(fs,repeat=2):
            if merges(ts,f,r):
                assert not answers[f] or answers[r]
                ok+=1
            elif answers[f] and not answers[r]:
                miss+=1
    assert miss
    print(ok,"permitted implications,",miss,"failures without alias condition")
