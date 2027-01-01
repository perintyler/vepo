from ties289 import *
r=Random(289)
w=Work()
for t in range(120):
    n=r.randint(2,12)
    path={i:r.randrange(5)for i in range(n)}
    G={i:[j for j in range(n)if not r.randrange(7)]for i in path}
    f=Tie(path,G,w)
    for T in range(32):
        if not T&~f.V:assert f.eval(T)==full(path,G,T)[0]
print(120,w)
G={i:[i+1]if i<9 else[]for i in range(10)}
path={i:i%9 for i in G}
f=Tie(path,G,w)
print('chain',f.eval(0),f.eval(1))
