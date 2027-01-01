"""A changed raw optimum requires a coherent proportional projection."""
from historymany_schedule_control import allcases
from historymutual_raw_control import raw


def run(where,build=False):
    n=changed=fresh=0
    for d in range(3):
        for w in [[0,1],[0,0,1]]:
            for m,u,_,a,b in allcases(d,w):
                if a[1]!=b[1]:
                    assert raw(u,w)
                    changed+=int(m>1)
                if a[1] is not None and a[1][1]>=100:
                    assert a[1]==b[1]
                    fresh+=1
                n+=1
    assert changed and fresh
    print(n,"raw comparisons,",changed,"branching changes,",fresh,"fresh wins")
