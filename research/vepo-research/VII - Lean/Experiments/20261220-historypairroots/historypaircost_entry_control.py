"""An exposed rival wins equality, including with a fresh endpoint."""
from historypaircost_joint_control import roots,answer


def probe(n,x=0,y=1):
    chain=list(range(100,100+n))+[x]
    return list(zip(chain,chain[1:]))+[(100,y)],[x,100]


def run(where,build=False):
    for k in range(2,26):
        h,g=roots(k)
        rows,w=probe(2*k)
        assert answer(h+rows,w)==answer(g+rows,w)==(2*k,0)
        rows,w=probe(2*k+1)
        assert answer(h+rows,w)==(2*k+1,0)
        assert answer(g+rows,w)==(2*k,2)
    print("24 exposed ties on each side of the budget boundary")
