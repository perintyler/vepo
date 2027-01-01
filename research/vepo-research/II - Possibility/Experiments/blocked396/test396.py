from blocked396 import *
from pathlib import Path
V,C,rep,R,L=data()
a,b=map(lambda word:decode(word,set(rep)),next(s.split()[1:]for s in (Path(__file__).parent/'main.log').read_text().splitlines()if s.startswith('endpoints')))
assert valid(a,C)and valid(b,C)
X,Y=({rep[i]for i in state}for state in (a,b))
D=sorted(a^b)
assert len(D)==8
allowed=[]
incident=[c for c in C if any(abs(x)in a^b for x in c)]
for m in range(1<<8):
    z=a^{i for j,i in enumerate(D)if m>>j&1}
    if valid(z,incident):allowed.append(z)
print('face',len(allowed),[sorted(x^a)for x in allowed])
todo=[a]
for x in todo:
    todo.extend(y for y in allowed if y not in todo and len({V[i-1]for i in x^y})<=2)
assert b not in todo
z=a
for group in [{1534},{1418,1426},{1649},{1616},{1550,1534}]:
    z=z^{i for i in rep if rep[i]in group}
    assert valid(z,C) and files(group,L)<=2
assert z==b
print('verified',len(todo))
H=targets()
assert run(sorted(L),R,H,Counter(rep.values()),X,Y,0,True)[0]=='unsat'
assert run(sorted(L),R,H,Counter(rep.values()),X,Y,1,False,2)[0]=='sat'
R=[(-1,2),(-2,3),(-3,1,4),(-3,-4,5)]
P=['00010','00111','11111','11100']
assert all(valid({i for i,b in enumerate(bits,1)if b=='1'},R)for bits in P)
assert all(sum(x!=y for x,y in zip(a,b))<=2 for a,b in zip(P,P[1:]))
assert all(not valid({i for i in range(1,5)if m>>(i-1)&1},R)for m in range(16)if m&7 not in (0,7))
print("Sol",len(P))
