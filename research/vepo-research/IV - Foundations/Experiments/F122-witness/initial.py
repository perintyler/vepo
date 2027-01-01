from wave_game import *
from math import log
g=Game(((),(0,0),(0,),(0,1)),Fraction(2,3),4,14)
t=certify(g)
for L,n in [(10,31),(100,310),(1,3),(1,2),(1,1)]:
    p=bound(g,t,n,repeat=L)
    print(L,n,float(p),-log(float(p))/(4*L))
for good in [False,True]:
    r=run(g,t,31,'0'*64,['a.py'],lambda p,i:Extension(i,p,f'{i:064x}'),
          inspect=lambda d,ps:{k:not good for k in ps},repeat=10)
    print(good,r.work,r.progress,[w.action for w in r.waves[::10]])
