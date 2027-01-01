"""Check exact strictness of the contest between hub and root."""
from historybranchraw_charge_control import model,words,group,answer,loss,distances


def run(where,build=False):
    count=ties=0
    for n in range(1,4):
        for s in range(2**n):
            h=model(n,s)
            for w in words(n,4):
                if 1 in w or not group(n,w):
                    continue
                a,b=(sum(distances(h,x)[c] for x in w) for c in [0,1])
                assert b-a==sum(loss(n,s,x) for x in w)-w.count(n+3)
                assert answer(h,w)==(min(a,b),int(b<a))
                ties+=a==b
                count+=1
    assert ties
    print(count,"score races,",ties,"ties won by hub")
