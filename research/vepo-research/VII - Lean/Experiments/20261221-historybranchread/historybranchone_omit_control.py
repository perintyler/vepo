"""Omitting the repeat fails here, but pairs work off the anchor leaf."""
from historybranchone_append_control import families,appended
from historybranches_structure_control import answer


def run(where,build=False):
    count=other=0
    for n,bits,g in families(7):
        if n:
            f=n+2
            h=appended(n,g)
            for i,b in enumerate(bits,2):
                assert answer(h,[i,0,f])==(3,0)
                count+=1
                if i!=2:
                    assert answer(h,[i,f])==((2,1) if b else (3,0))
                    other+=1
                else:
                    assert answer(h,[i,f])==(1,2)
    print(count,"shortened words,",other,"unanchored pair readings")
