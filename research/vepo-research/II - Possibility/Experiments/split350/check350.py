from verify349 import *
from pathlib import Path
a,b,V,C,rep,R,L=next(row for row in records()if row[0]==16)
models=(Path(__file__).parent/'main.log').read_text().splitlines()[-1].split()[1:]
states=[]
for text in models:
    m=int(text,16)
    S={v for v in range(1,len(V)+1)if m>>v&1}
    assert m==sum(1<<v for v in S)
    states.append(S)
k,r=verify(V,C,*states)
assert k==4 and set(r)==states[0]^states[1]
print("labels",sorted({V[i-1]for i in r}),"difference",len(r))
n=0
for mask in range(1<<len(r)):
    X=states[0]^{i for j,i in enumerate(r)if mask>>j&1}
    if all(any((abs(i)in X)==(i>0)for i in row)for row in C):n+=1
assert n==2
print("models",n)
