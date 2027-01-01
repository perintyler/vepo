"""The raw ID can return despite an intermediate change."""
from historyfrontier_verify_control import raw,answer,plan


def run(where,build=False):
    lo=[(4,2),(2,0),(5,3),(3,0)]
    mid=lo+[(4,1),(5,1)]
    hi=mid+[(4,0),(5,0)]
    w=[4,5]
    rows=[answer(g,w) for g in (lo,mid,hi)]
    assert rows==[(4,0),(2,1),(2,0)]
    qs=plan(where,[rows[0]])[rows[0]]
    assert [[raw(g,w,q) for q in qs] for g in (lo,mid,hi)]==[
        [True,True],[False,True],[True,False]]
    print(rows,"ID alone returns, combined test rejects both changes")
