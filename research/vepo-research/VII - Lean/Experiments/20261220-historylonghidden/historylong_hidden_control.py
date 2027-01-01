"""Replay complete observations with hidden vertices and a finite source budget."""
from itertools import product
from historyboth_entry_control import view
from historylong_distance_control import chains,schedules


def distinguish(k):
    path=[0,*range(100,100+k+2)]
    x=path[-1]
    return [(b,a) for a,b in zip(path,path[1:])]+[(x,1)],[0,x]


def run(where,build=False):
    count=0
    for d in range(3):
        h,g=chains(9)
        for fresh,edges in schedules(d):
            for n in range(5):
                for w in product([0,1]+fresh,repeat=n):
                    assert view(h+edges,w)==view(g+edges,w)
                    count+=1
    for k in range(3,15):
        h,g=chains(k)
        edges,w=distinguish(k)
        a,b=view(h+edges,w),view(g+edges,w)
        assert a[1]==1 and b[1]==0 and a[0]==b[0] and a[2]==b[2]
        short=[(101,100),(100,0),(101,1)]
        longword=[0]+[101]*(k+1)
        assert view(h+short,longword)[1]==1 and view(g+short,longword)[1]==0
    print(count,"bounded agreements, 12 longer schedules and 12 longer words separated")
