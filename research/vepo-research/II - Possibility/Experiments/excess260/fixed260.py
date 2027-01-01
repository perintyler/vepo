from cert260 import *
from random import Random
rng=Random(260)
masks={**shared,29:(1<<5)|(1<<8),30:(1<<1)|(1<<5)|(1<<8)}
def mark(i,a):
    if i in masks:return (not masks[i]>>a&1)<<sorted(masks).index(i)
    if i==20 and a>=9:return (a-9)<<6
    return 0
def sig(x):return sum(mark(i,a)for i,a in enumerate(x))
def charge260(x,y):
    return (x&y&0b110011).bit_count()+int(y>>6==2 or (y>>6==1 and x&y&12!=0))
assert sorted(masks)==[15,18,29,30,31,43]
def counts(Q):
    h=Graph(Q,A,True,None,w)
    T=[]
    for i,ch in h.nodes:
        if i<0:
            row={0:1}
            for z in ch:
                out=Counter()
                w.charge('pairsig',len(row)*len(T[z]))
                for a,n in row.items():
                    for b,m in T[z].items():out[a|b]+=n*m
                row=out
        else:
            row=Counter()
            for a,z in ch:
                for b,m in T[z].items():
                    w.charge('arcsig',1)
                    row[mark(i,a)|b]+=m
        T.append(row)
    zero=[[0]*12]*len(Q)
    val=h.score(zero)
    assert val[h.root][1]==sum(T[h.root].values())
    return T[h.root],lambda:h.get(zero,val,rng.randrange(val[h.root][1]))
U,f=counts(L)
W,h=counts(R)
hist=Counter()
for x,n in U.items():
    for y,m in W.items():hist[charge260(x,y)]+=n*m
print('masses',len(U),len(W),dict(sorted(hist.items())),sum(hist.values()))
print('share',[hist[i]/sum(hist.values())for i in range(6)],w)
model=build(L,R,A,w)
from pathlib import Path
import ast,json
old=Path(__file__).parent.parent
data=[ast.literal_eval(line.replace(') (','), ('))for line in (old/'maximum249'/'main.log').read_text().splitlines()if line.startswith('(')]
D={}
for line in (old/'geodesic258'/'main.log').read_text().splitlines():
    if line.startswith('route'):
        _,i,j,raw=line.split(' ',3)
        if int(i)!=0 or int(j)>11:continue
        for step in json.loads(raw):
            for k,a in step:D[int(j),k]=a
# Reconstruct donor representatives from complete paths of every donor 0→j.
X=[[0]*len(L)]
for j in range(1,12):X.append([D.get((j,i),0)for i in range(len(L))])
X=list(map(tuple,X))
assert hist[0]==ast.literal_eval((old/"front255"/"0.log").read_text().splitlines()[0][7:])[5]
for i,x in enumerate(X):
    assert inside(x,L if i<9 else R)
    assert all(T[x[p]]>>x[q]&1 for p,row in enumerate(A)for q,T in row.items())
pairs=list(product(X[:9],X[9:]))+[data[-1]]+[(f(),h())for _ in range(512)]
for x,y in pairs:
    d,n,_=shortest(model,A,x,y,w)
    assert d-hamming(x,y)==charge260(sig(x),sig(y))
print('checks',len(pairs),w)
