from paths import *
from itertools import product
from random import Random
rng=Random(3803)
symbols=[b'a\n',b'b\n']
def word(n=0): return tuple(rng.choice(symbols) for k in range(n+rng.randrange(3)))
count=hits=words=work=0
for i in range(120):
    rows=[]
    n=rng.randrange(2,9)
    for j in range(n):
        if j: rows.append((word(1),))
        x=word()
        y=word()
        if y==x: y+=tuple(symbols[:1])
        rows.append((x,y))
    p,u,_,_,_=local(rows)
    h=None
    if u:
        h,a,b,c=square(p,u)
        work+=b+c
        count+=1
    outputs={b''.join(z for w in option for z in w) for option in product(*rows)}
    words+=1<<n
    assert (len(outputs)<1<<n)==bool(h)
    if h:
        check(rows,h)
        hits+=1
print(count,hits,words,work)
