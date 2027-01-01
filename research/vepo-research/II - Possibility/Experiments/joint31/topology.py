import floors
from floors import _bits
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'balance29'))
from select_boxes import instances

def graph(g,f,off=0):
    b=floors.Budget()
    u,d=floors._reach(len(g),f,b)
    banned=0
    for i in _bits(off): banned|=d[i]
    part=[u[i]&d[i] for i in range(len(g)) if (u[i]&d[i])&-(u[i]&d[i])==1<<i and not banned>>i&1]
    reps=[x.bit_length()-1 for x in part]
    mask=sum(1<<i for i in reps)
    arcs=[]
    for i,v in enumerate(reps):
        for j,w in enumerate(reps):
            b.step()
            if v!=w and u[v]>>w&1 and not (u[v]&d[w]&mask&~((1<<w)|(1<<v))):
                arcs.append((i,j))
    return part,arcs,b

def order(n,arcs,b,fill=True):
    adj=[0]*n
    for i,j in arcs:
        adj[i]|=1<<j
        adj[j]|=1<<i
    def key(i):
        a=adj[i]
        m=0
        if fill and a&(a-1):
            for v in _bits(a):
                b.step()
                m+=(a&~adj[v]).bit_count()-1
        return m,a.bit_count(),i
    rem=(1<<n)-1
    steps=[]
    while rem:
        b.step(rem.bit_count())
        _,k,v=min(key(i) for i in _bits(rem))
        if k>=15: raise OverflowError(('width',k))
        nbr=adj[v]
        steps.append((v,nbr))
        for w in _bits(nbr):
            adj[w]=(adj[w]|nbr)&~((1<<v)|(1<<w))
        rem^=1<<v
    return steps
if __name__=='__main__':
    for tag,f,g,off in instances():
        part,arcs,b=graph(g,f,off)
        print(tag,len(part),len(arcs),b.steps)
        try:
            steps=order(len(part),arcs,b)
            print('width',max(a.bit_count() for i,a in steps),b.steps)
        except OverflowError as err: print('capped',err)
