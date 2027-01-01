"""Contrast first acquisition and first future hit."""
from historypreview_compare_control import language


def need(t):
    first={}
    for k,h in t:
        if k is not None:
            first.setdefault(k,h)
    return frozenset(k for k in first if first[k])


def run(where,build=False):
    assert not need([(0,False),(0,True)])
    assert need([(None,False),(1,True)])=={1}
    count=0
    for t in language((2,2,(1,1,1)),(1,0,1),5):
        for i in range(len(t)+1):
            must=need(t[i:])
            assert must<={k for k,b in t[:i]} and len(must)<=min(i,len(t)-i)
            count+=1
    print(count,"cuts with first-success obligations")
