"""Include disconnected pairs, both orders, and repeated input."""
from historypaircost_joint_control import roots,product,schedules
from historyboth_entry_control import view


def run(where,build=False):
    h,g=roots(2)
    n=absent=0
    for d in range(5):
        for fresh,rows in schedules(d):
            ids=[0,1]+fresh
            for w in product(ids if d<4 else fresh[-1:],ids):
                a=view(h+rows,list(w))
                assert a==view(g+rows,list(w))
                absent+=int(a[1] is None)
                n+=1
    assert 0<absent<n
    print(n,"pair agreements,",absent,"joint absences on raw inputs")
