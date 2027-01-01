from all591 import *
from reward589 import Rewards
def check_lower(p,H,A,rows):
    w=Work()
    fixed,_=simplify_units(rows+[(-2209,)]+[c for j in H for c in soft(*p.chunks[j][2:4],True)],w)
    P={i-pay for i in fixed if pay<=i<TRUE}
    overlap=[(sorted(D),sorted(P&F)) for L,D,F in linked(cores()) if D-set(H) and P&F]
    print('paid',len(P),overlap,'extra',sorted(P-{i for D,U in cores() for i in U}))
    assert not overlap
    return P|{i for D,U in cores() for i in U}
if __name__=='__main__':
    p,C,J,ix,A,rows=data()
    H=clean()[0][0]+[1591,1601,1602,1603,1604,1605]
    check_lower(p,H,A,rows)
