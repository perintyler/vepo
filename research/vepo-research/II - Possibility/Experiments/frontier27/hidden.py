from itertools import product,combinations_with_replacement
from collections import Counter
from math import comb

def brute(costs):
    s=len(costs)
    n=s*5
    events=[]
    for values in product(range(3),repeat=n):
        # state 0 = off, 1 = on, 2 = optional
        if any(values[s:]) and any(k!=1 for k in values[:s]): continue
        d=values.count(2)
        cost=sum(v for i,v in enumerate(costs) if values[i])
        assert d*sum(costs)<=cost*4*s
        if d*sum(costs)==cost*4*s: events.append((values,d,cost))
    assert len(events)==2 and {d for _,d,_ in events}=={0,4*s}
    return events

def profiles(s):
    # Count sorted multisets by total without enumerating the graph's menus.
    rows=[Counter() for _ in range(s+1)]
    rows[0][0]=1
    for a in range(s,2*s+1):
        for k in range(1,s+1):
            for value,mass in rows[k-1].items(): rows[k][value+a]+=mass
    assert sum(rows[s].values())==comb(2*s,s)
    print(s,max(rows[s].values()),sum(map(len,rows)))

if __name__=='__main__':
    assert brute([2,4])==brute([3,3])
    for s in (2,4,8,16,32): profiles(s)
