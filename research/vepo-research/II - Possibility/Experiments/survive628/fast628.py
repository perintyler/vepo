from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
from attached_rules import TRUE
from order_blocks import Work

offset=10000
def inputs():
    path=Path(__file__).parent.parent/'compose584/main.log'
    assert sha256(path.read_bytes()).hexdigest()=='ea13779500f8e51c7fee7b9abc689756d74d1d2362313045015527e3d615aa68'
    K,n,_,variables,C,_,H,R=json.loads(path.read_text().splitlines()[0][6:])
    D={j:tuple(K[j][2:4]) for j in sorted(H)}
    assert max(variables)<offset and offset+max(H)<TRUE
    L,N=[{j for j in D if t[j]} for t in R]
    assert L|N==set(D)
    return variables,list(map(tuple,C)),D,L,N

def project(variables,C,D,w,exact=True,limit=400):
    at=defaultdict(set)
    live=set()
    literals=0
    watch=defaultdict(set)
    watches={}
    def erase(row):
        nonlocal literals
        live.remove(row)
        literals-=len(row)
        for t in row:at[t].remove(row)
        if row:watch[watches.pop(row)].remove(row)
    def insert(c):
        nonlocal literals
        s=set(c)-{-TRUE}
        if TRUE in s or any(-t in s for t in s):return
        row=tuple(sorted(s))
        if row in live or () in live:return
        if len(row)<=8 and (1<<len(row))<sum(len(watch[t]) for t in row):
            w.charge("subset",1<<len(row))
            if any(z in live for k in range(1,len(row)) for z in combinations(row,k)):
                w['skipped']+=1
                return
        else:
          for t in row:
            w.charge('forward',len(watch[t]))
            if any(len(r)<len(row) and s.issuperset(r) for r in watch[t]):
                w['skipped']+=1
                return
        if row:
            v=min(row,key=lambda t:len(at[t]))
            w.charge('backward',len(at[v]))
            for r in list(at[v]):
                if s.issubset(r):
                    w['removed']+=1
                    erase(r)
            watch[v].add(row)
            watches[row]=v
        if len(live)>=100000 or literals+len(row)>1000000:raise OverflowError('working rows')
        live.add(row)
        literals+=len(row)
        for t in row:at[t].add(row)
        w['peak']=max(w['peak'],len(live))
        w['cells']=max(w['cells'],literals)
        w['width']=max(w['width'],len(row))
    for c in C:insert(c)
    for j,pair in D.items():
        for t in pair:insert((-offset-j,t))
        if exact:insert((offset+j,*(-t for t in pair)))
    archive=[]
    hidden=set(variables)
    def score(i):
        a,b=len(at[i]),len(at[-i])
        return a*b,a+b,i
    while hidden:
        w.charge('order',len(hidden))
        i=min(hidden,key=score)
        if score(i)[0]>limit:break
        hidden.remove(i)
        pos,neg=sorted(at[i]),sorted(at[-i])
        w.charge('pairs',len(pos)*len(neg),1000000)
        w.charge('archive',len(pos),200000)
        w.charge('archive_literals',sum(map(len,pos)),1500000)
        archive.append((i,pos))
        for c in pos+neg:erase(c)
        for a in pos:
            for b in neg:
                w.charge('resolve',len(a)+len(b))
                insert((set(a)|set(b))-{i,-i})
    w["left"]=len(hidden)
    return tuple(sorted(live)),archive

if __name__=="__main__":
    from normal613 import counter
    from run628 import inputs628
    V,C,D=inputs628("ground")
    w=Work()
    try:
        Q,A=project(V,C,D,w,False,1000000)
        assert not w["left"] and all(t<-offset for row in Q for t in row)
        print('minimal',len(Q),Counter(map(len,Q)))
        print('count',counter(Q,{offset+j for j in D},w))
    except OverflowError as exc:print('limit',str(exc))
    finally:print(dict(w))
