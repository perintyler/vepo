"""Check the symbol inequality on lists satisfying only single-flip coverage."""
from itertools import product
from historybranchsymbols_tips_control import witness,obligations,words,bits


def run(where,build=False):
    n=2
    ws=list(words(n,3))
    checked=weak=0
    for s in range(4):
        costs=[witness(n,s,w) for w in ws]
        for i,j in product(range(len(ws)),repeat=2):
            if costs[i]|costs[j]!=3:
                continue
            assert len(ws[i])+len(ws[j])>=n+obligations(s,3)
            checked+=1
            weak+=all(bits(n,s,w)==bits(n,3^s,w) for w in (ws[i],ws[j]))
    assert checked
    w=[2,3,5,5]
    assert witness(2,1,w)==3 and bits(2,1,w)==bits(2,2,w)
    print("length four covers both flips and misses the opposite pattern")
    print(checked,"neighbor-covering pairs,",weak,"miss opposite pattern")
