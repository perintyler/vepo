"""Compare full costs and absence after padding one survivor."""
from itertools import permutations
from historyoldpad_arrange_control import rows,chain,observe


def run(where,build=False):
    yes=no=0
    for h in rows():
        for w in permutations(h):
            if len(observe(h,w)[0])<2:
                continue
            for d in range(4):
                v,g,_,a=chain(h,w,d)
                b=observe(g,v[::-1])[2]
                assert b==(None if a is None else (a[0]+d,a[1]))
                yes+=int(b is not None)
                no+=int(b is None)
    assert min(yes,no)>0
    print(yes,"winner shifts,",no,"joint absences after reversing padded inputs")
