"""Per-query categories cost one tip each even with both answer bits."""
from historybranchsymbols_selected_control import words,bits


def witness(n,s,w):
    r=bits(n,s,w)
    return sum(1<<i for i in range(n) if r!=bits(n,s^(1<<i),w))


def obligations(s,mask):
    return (s&mask).bit_count()+bool(mask&~s)


def run(where,build=False):
    count=tight=both=0
    for n in range(1,4):
        for w in words(n,4):
            for s in range(2**n):
                mask=witness(n,s,w)
                cost=obligations(s,mask)
                assert cost<=w.count(n+3)
                tight+=0<cost==w.count(n+3)
                both+=bool(mask&s and mask&~s)
                count+=1
    assert both
    print(count,"payments,",tight,"positive tight,",both,"affect both sides")
