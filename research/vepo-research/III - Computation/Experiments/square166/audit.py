from graph import closure,cyclic,step,stats,optimum
from itertools import combinations,product
from collections import Counter
from pathlib import Path
import sys,json
def audit(file):
    table=json.loads(Path(file).read_bytes())
    hist=Counter()
    seq=[]
    G=[(0,2),(0,2),(1,2),(0,3),(1,3),(1,3)]
    for t,c in enumerate(table):
        H=[g for i,g in enumerate(G) if c['active']>>i&1]
        oracle=6+len(set().union(*H))-optimum(H)
        assert oracle==c['oracle']
        for mode in ('flood','round'):
            v=c['result'][mode]
            if v['probes']>oracle:print('loss',mode,t,c['active'],oracle,v['probes'])
            hist[mode,v['calls']]+=1
            seq.append([(e['path'],e['idx']) for e in v['tape']])
        step('native')
    for i,(u,v) in enumerate(G):
        for x,y in ((u,v),(v,u)):
            H=[e for e in G if y not in e]
            assert closure(H,x)==set(range(4))-{y} and optimum(H)==3
            assert optimum(H+[G[i]])==4
    print(hist)
    return seq
assert audit(sys.argv[1])==audit(sys.argv[2])
G=list(product(range(3),range(3,6)))[1:]
for i,(a,b) in enumerate(G):
    for x,y in ((a,b),(b,a)):
        H=[e for e in G if y not in e]
        assert optimum(H)==5 and optimum(H+[(a,b)])==6
def heavy(G):
    bad=set()
    V=set().union(*G)
    for m in range(4,min(7,len(V))):
        for a in combinations(V,m):
            step('sets')
            S=set(a)
            H=[e for e in G if S.intersection(e)]
            if len(H)>7:continue
            I=[e for e in H if set(e)<=S]
            if len(I)>=m and closure(I,a[0])==S:
                for x,y in H:
                    if (x in S)!=(y in S):bad.add((x,y) if x in S else (y,x))
    assert any((x,y) not in bad or (y,x) not in bad for x,y in G),G
def trap(G):
    for x,y in G:
        for i,j in ((x,y),(y,x)):
            H=[e for e in G if j not in e]
            if not cyclic(H,closure(H,i)):return False
    return True
count=Counter()
for n in range(1,13):
    for G in combinations(list(product(range(3),range(3,7))),n):
        step('graphs')
        heavy(G)
        if trap(G):count[n]+=1
print(count,stats)
assert min(count)==8
