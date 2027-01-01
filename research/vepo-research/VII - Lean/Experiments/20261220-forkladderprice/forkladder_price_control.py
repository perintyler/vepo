"""Test both prices on the same layout of crossings."""
from forkladder_shape_control import batch,observe,member
from forktoll_maxima_control import chain


def run(where,build=False):
    xs=[2,3,4]
    cases=[]
    for i in [1,5]:
        g=[(x,i) for x in xs]
        alt=g+chain(2,4,6,4)
        cases.extend((xs,p,10,i,h) for p,h in [(g,5),(alt,5),(alt,4)])
    result=batch(where,cases)
    for j in [0,3]:
        base,alt,short=result[j:j+3]
        assert base[0] and not alt[0] and short[0]
        assert base[3][0]==alt[3][0] and base[3][2]==alt[3][2]
        assert alt[3][1]==(15 if j==0 else 14,4)
        assert len(base[2])==len(alt[2])==len(short[2])+1==(8 if j==0 else 7)
        assert not member(xs,cases[j+2][1],cases[j+2][3])
    print("8 and 7 inputs suffice. Each shorter construction misses the five-edge path.")
