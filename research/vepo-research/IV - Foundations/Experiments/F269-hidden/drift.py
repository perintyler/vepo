from collections import deque
from fractions import Fraction
count=0
root=(0,0,1,2,3)
def reach(graph,r):
    out={r:()}
    pending=deque([r])
    while pending:
        s=pending.popleft()
        for t in graph[s]:
            if t not in out:
                out[t]=out[s]+(t,);pending.append(t)
    return out

def moves(s):
    return tuple(s[1:]+(x,) for x in sorted(set(s))
                 if s[::-1].index(x)%2==0 and len(set(s[1:]+(x,)))==4)
G={}
pending=[root]
while pending:
    count+=1
    assert count<=30000
    s=pending.pop()
    if s in G:continue
    G[s]=moves(s)
    pending.extend(G[s])
back={s:[] for s in G}
for s in G:
    for t in G[s]:back[t].append(s)
A=reach(G,root);B=reach(back,root)
pivots={}
for s in G:
    for t in G[s]:
        if t not in B:continue
        count+=1
        assert count<=30000
        path=A[s]+(t,)+tuple(reversed((root,)+B[t]))[1:]
        assert path[-1]==root and all(b in G[a] for a,b in zip((root,)+path,path))
        word=[v[-1] for v in path]
        v=[Fraction(word.count(i)) for i in range(4)]
        for k,row in sorted(pivots.items()):
            v=[a-v[k]*b for a,b in zip(v,row)]
        if any(v):
            k=next(i for i,x in enumerate(v) if x)
            pivots[k]=[x/v[k] for x in v]
            print('loop',''.join(map(str,word)),[word.count(i) for i in range(4)])
print(len(G),len(B),len(pivots),count)
