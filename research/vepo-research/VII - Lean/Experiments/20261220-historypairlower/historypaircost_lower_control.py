"""Contrast list length with number of distinct inputs in the lower bound."""
from historypaircost_entry_control import roots,answer,probe


def run(where,build=False):
    changes=0
    for k in range(2,26):
        h,g=roots(k)
        rows,w=probe(2*k)
        assert answer(h+rows,w)==answer(g+rows,w)
        for n in range(2,12):
            word=w[:1]+w[1:]*n
            if answer(h+rows,word)[1]!=answer(g+rows,word)[1]:
                changes+=1
    assert changes==1
    h,g=roots(2)
    rows,w=probe(4)
    assert answer(h+rows,[0,100,100])==(8,0)
    assert answer(g+rows,[0,100,100])==(7,2)
    print(changes,"switches for repetitions of the fresh input")
