from math import inf
from collections import deque,Counter
from functools import cache
from pathlib import Path
N,D,K,B=20,4,3,30
cost=Counter()
table={}
choice={}
def rows(m,d,k,b):
    if b<0:return (inf,)*(m+1)
    if m==0:return (0,)
    if k==0:return (inf,)*(m+1)
    if d==0:return (0,)*(m+1)
    return table[m,d,k,b]
def build(m,d,k,b):
    best=[inf]*(m+1)
    pick=[None]*(m+1)
    for t in range(1,m+1):
        s=rows(m-t,d,k-1,b)
        f=rows(m-1,d-1,k,b-t+1)
        # u unknown before submission, w unknown after success
        w=0
        active=deque()
        for u in range(m+1):
            if u:
                x=u-1
                val=f[x]-x
                while active and active[-1][1]<=val:active.pop()
                active.append((x,val))
                cost['insert']+=1
            lo=max(0,u-t)
            hi=min(u,m-t)
            w=max(w,lo)
            while True:
                while active and active[0][0]<w:active.popleft()
                fail=active[0][1]+u-1 if active else 0
                cost['cross']+=1
                if fail<=s[w] or w==hi:break
                w+=1
            v=max(fail,s[w])
            z=w
            if w>lo:
                prev=max(s[w-1],fail,f[w-1]+u-w)
                cost['prev']+=1
                if prev<v:v,z=prev,w-1
            if v<best[u]:
                best[u]=v
                pick[u]=(u-z,t-u+z)
    assert best==sorted(best)
    table[m,d,k,b]=tuple(best)
    choice[m,d,k,b]=pick
def interior(m,d,k,b,row):
    # Find strict peaks of child V(x)-x within a feasible range.
    cur=[v-x for x,v in enumerate(row)]
    for j in range(1,m):
        if cur[j]==inf:break
        if cur[j]>cur[j-1] and cur[j]>min(cur[j+1:]):
            end=next(i for i in range(j+1,m+1) if cur[i]<cur[j])
            return m,d,k,b,row,j,end
witness=None
for m in range(1,N+1):
    for d in range(1,D+1):
        for k in range(1,K+1):
            for b in range(B+1):
                build(m,d,k,b)
                if not witness:witness=interior(m,d,k,b,table[m,d,k,b])
    if m%5==0:print('through',m,cost,witness,flush=True)
print('cells',sum(map(len,table.values())))
assert cost['prev']+cost['cross']<8000000
src=(Path(__file__).parent.parent/'joint116/policy.py').read_text()
ns={}
exec(src,ns)
direct=ns['Solver']()
actual=0
for (m,d,k,b),r in table.items():
    for u,v in enumerate(r):
        if m<=8 and b<=10:
            assert direct.plan(u,m-u,d,k,b)[0]==v
        if v==inf:continue
        a,c=choice[m,d,k,b][u]
        assert 0<=a<=u and 0<=c<=m-u and a+c
        z=rows(m-a-c,d,k-1,b)[u-a]
        child=rows(m-1,d-1,k,b-a-c+1)
        for j in range(1,a+1):
            z=max(z,j-1+child[u-j])
        actual+=a+1
        assert z==v
print('direct steps',direct.steps,actual)
assert direct.steps+actual<=8000000

