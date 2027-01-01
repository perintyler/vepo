"""Recover all coordinates with the same extension across histories."""
from historybranchone_append_control import families,appended
from historybranches_structure_control import answer


def run(where,build=False):
    count=0
    for n,bits,g in families(8):
        if n:
            f=n+2
            h=appended(n,g)
            for i,b in enumerate(bits,2):
                assert answer(h,[i,0,f,f])==((4,1) if b else (5,0))
                count+=1
    print(count,"shortcut readings")
