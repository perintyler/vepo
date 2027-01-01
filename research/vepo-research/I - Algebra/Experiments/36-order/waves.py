from start import load
from collections import Counter


def test():
    g,p,_=load()
    sets=[s for s,_ in p.values()]
    cap=max(map(len,sets))
    peak=max(sets,key=len)
    remaining={i:s for i,s in enumerate(sets) if not s<=peak}
    pool=frozenset().union(*remaining.values())
    print('peak',cap,'remaining',len(remaining),'distinct',len(pool),'outside',len(pool-peak))
    # For three waves with peak in middle, connected components sharing outside
    # rows must stay on the same side. If peak first, at the next wave all its
    # rows required later must be retained.
    components=[]
    while remaining:
        i,s=remaining.popitem()
        component=[i]
        while True:
            nxt=next((j for j,t in remaining.items() if (s&t)-peak),None)
            if nxt is None:
                break
            s=s|remaining.pop(nxt)
            component.append(nxt)
        components.append((s,component))
    print('pieces',[(len(s),len(s-peak),len(c)) for s,c in components])
    left,right=set(),set()
    for s,c in sorted(components,key=lambda t:-len(t[0])):
        if len(s|left)<=len(s|right):
            left.update(s)
        else:
            right.update(s)
    print('greedy',len(left),len(right))
    for a in range(1,len(sets)-1):
        for b in range(a+1,len(sets)):
            x,y,z=(set().union(*gs) for gs in (sets[:a],sets[a:b],sets[b:]))
            if max(len(x),len(y|(x&z)),len(z))<=cap:
                print('three ordered',a,b,len(x),len(y|(x&z)),len(z))
                return
    print('no ordered split')


if __name__=='__main__':
    test()
