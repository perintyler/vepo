"""Survivors retain all old members except the selected root."""
from itertools import permutations
from historyoldpad_arrange_control import rows,chain,observe


def run(where,build=False):
    n=0
    for h in rows():
        for w in permutations(h):
            if len(observe(h,w)[0])<2:
                continue
            for d in range(4):
                v,g,top,_=chain(h,w,d)
                actual=observe(g,v+v[:2])[0]
                assert actual==([100]+top[1:] if d else top)
                n+=1
    h={0:{0:0,1:1},1:{1:0,2:1},2:{2:0},3:{3:0}}
    assert observe(h,[0,1,2,3])[0]==[0,3]
    v,g,_,_=chain(h,[0,1,2,3],3)
    assert observe(g,v)[0]==[100,3]
    print(n,"ordered replacements plus simultaneous removal control")
