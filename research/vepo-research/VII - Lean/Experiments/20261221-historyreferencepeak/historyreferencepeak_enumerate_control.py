"""Challenge the maximizer description on all short histories."""
from historyreference_choice_control import certs,family


def maximal(ids,g):
    extra=dict(e for e in g if e not in list(zip(ids,ids[1:])))
    delta=[]
    for x,y in extra.items():
        i=ids.index(x)
        b=int(i>0 and ids[i-1] not in extra and (ids.index(y)-i)%2==0)
        delta.append(1-(len(ids)-i-1)//2+b)
    return delta.count(1)==1 and min(delta)>=0


def run(where,build=False):
    for n in range(4,8):
        ids=[3,1,4,2,0,6,5][:n]
        graphs=list(family(ids))
        plans=[]
        for i in range(0,len(graphs),80):
            plans.extend(certs(where,ids,graphs[i:i+80]))
        peak=(n-1)**2//4+1
        win=[len(p)==peak for p in plans]
        assert all(len(p)<=peak for p in plans)
        assert win==[maximal(ids,g) for g in graphs]
        assert sum(win)==1 if n==4 else sum(win)>1
        print(n,len(win),sum(win),"maximizers")
