from transfer263 import *
from random import Random
rng=Random(264)
w=Work()
def validrows(data):
    paths,D,B,u,uses=generate(data,w)
    return {tuple(v[a]for v,a in zip(D,X))for X in product(range(len(data)),repeat=len(paths))if valid(X,u,uses)}
def peak(Z):
    d={x:{y:hamming(x,y)for y in Z}for x in Z}
    for z,x,y in product(Z,repeat=3):
        d[x][y]=min(d[x][y],max(d[x][z],d[z][y]))
    return max(max(row.values())for row in d.values())
a,b,c=b'x();\n',b'fn x() {}\n',b''
data=[{'a':a+b,'b':c},{'a':a,'b':b},{'a':a+b,'b':b}]
print('three',[peak(validrows(data[:j]))for j in [1,2,3]])
rates=Counter()
for _ in range(120):
    data=[]
    for j in range(3):
        row={str(i):b''for i in range(3)}
        for name in (b'x',b'y'):
            row[str(rng.randrange(3))]+=name+b'();\n'
            if rng.randrange(3):row[str(rng.randrange(3))]+=b'fn '+name+b'() {}\n'
        data.append(row)
    U,V=validrows(data[:2]),validrows(data)
    assert U<=V
    rates[peak(V)-peak(U)]+=1
print(rates,w)
