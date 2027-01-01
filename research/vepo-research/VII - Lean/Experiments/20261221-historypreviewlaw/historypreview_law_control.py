"""Independent games across short horizons with a real error letter."""
from historypreview_compare_control import language,game,criterion,product


def run(where,build=False):
    caps=[(0,0,(0,0,0)),(1,1,(1,1,2)),(2,2,(0,1,2))]
    total=work=0
    for src,f,n in product(caps,[(0,1,2),(1,0,1)],range(5)):
        ts=language(src,f,n)
        for dst,d in product(caps,range(n+2)):
            assert game(ts,d,dst)==criterion(src,dst,f,n,d)
            work+=len(ts)
            total+=1
    assert work<1000000
    print(total,"games,",work,"trace evaluations")
