"""A permuted proportional query can have a differently ordered maximal list."""
from historydirect_menu_control import examples,observe,ratio
from itertools import product


def run(where,build=False):
    n=changed=0
    for w,c,h,g in examples(where,[[0,1,2],[0,1,1,2]]):
        for v in product(h,repeat=4):
            u=list(reversed(v))*2
            assert ratio(u,v)
            for rows in [h,g]:
                a,x,y=observe(rows,u)
                b,t,z=observe(rows,v)
                assert set(a)==set(b) and x==t and y==z
                changed+=int(a!=b)
                n+=1
    assert changed
    print(n,"scaled reversal tests,",changed,"different orders with equal winners")
