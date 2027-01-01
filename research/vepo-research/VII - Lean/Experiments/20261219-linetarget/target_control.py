"""Enumerate simultaneous LCS rows from the empty target in shortlex order."""
from itertools import chain,combinations
from collections import deque,Counter
from functools import cache
words=["AGB","AGDMM","CMMGB","CMMGDMM"]
alphabet="ABCDGM"

def update(row,w,c):
    v=[0]
    for i,t in enumerate(w):
        v.append(max(v[-1],row[i+1],row[i]+(c==t)))
    return tuple(v)

def profile(state):
    return tuple(row[-1] for row in state)

def costs(p):
    return tuple(len(w)-2*m for m,w in zip(p,words))

def normalize(p):
    d=costs(p)
    return tuple(x-d[0] for x in d[1:])

def mixed(v):
    return v[2]-v[1]-v[0]

def run():
    start=tuple((0,)*(1+len(w)) for w in words)
    names={start:""}
    queue=deque([start])
    profiles={}
    forms={}
    while queue:
        s=queue.popleft()
        p=profile(s)
        profiles.setdefault(p,names[s])
        forms.setdefault(normalize(p),names[s])
        for c in alphabet+"?":
            t=tuple(update(row,w,c) for row,w in zip(s,words))
            if c=="?":
                assert t==s
            if t not in names:
                assert len(names)<50000
                names[t]=names[s]+c
                queue.append(t)
    for label,data in [("states",names),("profiles",profiles),("normalized",forms)]:
        k=max(map(len,data.values()))
        print(label,len(data),"max length",k,"example",next(v for v in data.values() if len(v)==k))
    print("multiplicities",Counter(map(mixed,forms)))
    for r in sorted(set(map(mixed,forms))):
        print(r,next((k,v) for k,v in forms.items() if mixed(k)==r))
    return names,profiles,forms

if __name__=="__main__":
    run()
