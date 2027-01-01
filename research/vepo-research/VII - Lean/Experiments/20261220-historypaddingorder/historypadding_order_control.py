"""Check simultaneous removal and ordered first occurrences."""
from historypadding_split_control import examples
from historyacyclic_image_control import dags
from historyboth_entry_control import view


def run(where,build=False):
    n=0
    for _,_,_,test in examples():
        if test is None:
            continue
        v,e,tips=test
        for g in dags():
            assert view(g+e,v)[0]==tips
            n+=1
    v=[101,100,101,0,1,102]
    e=[(101,102),(102,0),(100,1)]
    assert view(e,v)[0]==[101,100]
    assert view(e[1:],v)[0]!=[101,100]
    print(n,"ordered survivor checks and a broken chain control")
