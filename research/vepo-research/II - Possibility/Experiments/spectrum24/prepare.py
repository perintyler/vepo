from pathlib import Path
import csv,itertools,random,sys,ast,json
study=Path(__file__).resolve().parent
base=study.parent
sys.path[:0]=[str(base/'regret22'),str(base/'sensitivity18')]
from real import data
from preference import Preferences

def write(file,n,f,order):
    p=Preferences(n,f,order)
    nodes=p._m.nodes
    live={p._root[1]}
    for i in range(p._root[1],0,-1):
        if i in live: live.update(nodes[i][1:3])
    assert p._root[0]==0 and 0 in live
    idx={i:k for k,i in enumerate(sorted(live))}
    print(n,len(live),file=file)
    for v in sorted(live-{0}):
        k,l,h,d=nodes[v]
        print(k,idx[l],idx[h],d,file=file)
    for j in range(n):
        print(p._down[j],p._up[j],file=file)
    return p

def realset():
    n,r,e,order=data()
    active={abs(i) for row in r for i in row}
    # Two dummy isolated signs suffice even for a link between free edits.
    free=sorted(set(order)-active)
    active.update(free[:2])
    order=[i for i in order if i in active]
    mapping={v:j+1 for j,v in enumerate(order)}
    remapped=[(-mapping[-a],mapping[b]) for a,b in r]
    return n,r,order,free,remapped

if __name__=='__main__':
    n,r,order,free,f=realset()
    with open(sys.argv[2],'w') as file:
        p=write(file,len(order),f,list(range(1,len(order)+1)))
    print('order',order,'free',free)
    print('allocated',p.base_nodes,p.base_calls)

