from probe405 import *

ALL=(1<<85)-1

def scopes(names,p):
    words=defaultdict(dict)
    for i,name in enumerate(names):
        for j in range(4):
            words[j,len(name)][name.encode()]=1<<(4*i+1+j)
    occ=defaultdict(Counter)
    for path,w in p.items():
        past=0
        parts=path.encode().split(b"/")
        for i,s in enumerate(parts):
            j=0 if len(parts)==1 else 1 if not i else 2 if i+1==len(parts) else 3
            k=j,len(s)
            if k in words:
                occ[k][s,past]+=w
                past|=words[k].get(s,0)
    for k,d in sorted(words.items()):
        local=sum(d.values())
        scope=local
        for s,prev in occ[k]:
            scope|=prev
        yield k,d,occ[k],scope

def rows(scope):
    x=scope
    while x:
        yield x
        x=(x-1)&scope
    yield 0

def profile(d,h,x):
    e=tuple(s for s,v in d.items() if v&x)
    c=Counter()
    for (s,prev),w in h.items():
        if not prev&x:
            c[s]+=w
    return e,c
