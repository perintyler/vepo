"""Contrast one weighted question with two short ones for a proper singleton."""
from historybranchjoint_word_control import probes,model,joint
from historybranchtrade_menus_control import menus


def run(where,build=False):
    lookup={(n,s):a for n,s,a,_ in menus(where,7)}
    count=0
    for n,i,w in probes(where,7):
        if n<2:
            continue
        a=lookup[n,1<<i]
        assert len(w)-sum(map(len,a))==n-1 and len(a)==2
        for p in [[w],a]:
            rows=[[joint(model(n,t),v) for v in p] for t in range(2**n)]
            assert rows.count(rows[1<<i])==1
        count+=1
    print(count,"strict question and length tradeoffs")
