import sys
from itertools import combinations,product
left=180000
def pay(n=1):
    global left
    assert left>=n
    left-=n
def cubes(d,f):
    for k in range(f+1):
        for toggles in combinations(range(d),k):
            free=sum(1<<i for i in toggles)
            for i in range(1<<d):
                pay()
                if not i&free:
                    yield tuple(i+sum(1<<b for b in s) for j in range(k+1) for s in combinations(toggles,j))
def good(colors,faces):
    for g in faces:
        pay(len(g)+1)
        w=[colors[v] for v in g]
        if w.count(min(w))!=1:return g
    return None
print(sys.version)
for d in range(8):
    h=d//2+1
    schedule=([1] if d==0 else (list(range(1,h+2))+list(range(h-1,0,-1)))[:d+1])
    pay(1<<d)
    colors=[schedule[i.bit_count()] for i in range(1<<d)]
    assert max(colors)==(1 if d==0 else d//2+2)
    faces=list(cubes(d,min(2,d)))
    assert not good(colors,faces)
    naive=[1+min(i.bit_count(),d-i.bit_count()) for i in range(1<<d)]
    residue=[i.bit_count()%3 for i in range(1<<d)]
    print(d,schedule,len(faces),'fold',good(naive,faces),'mod3',good(residue,faces))
print('charges',180000-left)

