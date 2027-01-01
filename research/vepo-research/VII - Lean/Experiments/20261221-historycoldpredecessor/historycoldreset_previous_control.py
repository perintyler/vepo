"""A successor determines its predecessor with the same encoded acquisition."""
from historycoldreset_labels_control import product,cuts


def run(where,build=False):
    count=0
    for d in range(4):
        prev={}
        for n in range(5):
            for t in product([(0,False),(1,True),(None,False)],repeat=n):
                vs=cuts(t,d)
                for a,x,b in zip(vs,t,vs[1:]):
                    assert prev.setdefault(b,(a,x))==(a,x)
                    count+=1
    print(count,"backward steps")
