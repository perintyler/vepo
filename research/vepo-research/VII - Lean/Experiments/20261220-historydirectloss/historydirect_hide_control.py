"""Test hidden profiles including deduplicated and permuted queries."""
from itertools import product
from historydirect_menu_control import examples,observe,ratio


def run(where,build=False):
    n=0
    for w,c,h,g in examples(where,[[0,1],[1,0,1],[0,1,2],[0,1,0,2]]):
        for length in range(2,7):
            for v in product(h,repeat=length):
                a,x,u=observe(h,v)
                b,y,t=observe(g,v)
                assert a==b and set(w)-set(a) and u==t
                assert (x!=y)==ratio(v,w)
                n+=1
    print(n,"maximal observations agree, including all differing raw queries")
