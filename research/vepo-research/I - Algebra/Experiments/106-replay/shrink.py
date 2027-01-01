from replay import farthest
from footprints import Footprints
from functools import cache
from itertools import combinations,permutations
R=[2,1,1,1,0,1,0]
H=[(4,5),(0,2),(2,6),(1,4),(1,2),(1,6),(0,4)]+[(i,) for i in range(7)]
S=[None,None,True,False,False,None,False]
T=[(2,), (2,6), (5,), (4,), (1,6), (2,6)]
def score(r,h,s,t,show=False):
    g=Footprints(r,h,2)
    @cache
    def run(j,f,u):
        if j:
            e=t[j-1]
            f,u=f.difference(e),u.union(e)
        return min((len(q)+c,(q,)+plan) for k in range(min(len(u),2 if j else len(u))+1)
              for q in combinations(sorted(u),k) if g.viable(f,u.difference(q))
              for c,plan in ([run(j+1,f,u.difference(q))] if j<len(t) else [(0,())]))
    a=farthest(r,h,s,t)
    b,c=run(0,frozenset(i for i,v in enumerate(s) if v is False),frozenset(i for i,v in enumerate(s) if v is None))
    if show:print(r,h,s,t,'greedy',a,'best',c,b)
    return sum(map(len,a))-b
def reduce(r,h,s,t):
    while True:
        ok=False
        for j in range(len(t)):
            if score(r,h,s,t[:j]+t[j+1:]):
                t=t[:j]+t[j+1:]; ok=True; break
        if ok:continue
        for j,e in enumerate(h):
            if e not in t and score(r,h[:j]+h[j+1:],s,t):
                h=h[:j]+h[j+1:]; ok=True; break
        if ok:continue
        for j in range(len(r)):
            if any(j in e for e in t):continue
            r2=r[:j]+r[j+1:];s2=s[:j]+s[j+1:]
            h2=[tuple(i-(i>j) for i in e) for e in h if j not in e]
            if score(r2,h2,s2,[tuple(i-(i>j) for i in e) for e in t]):
                r,h,s,t=r2,h2,s2,[tuple(i-(i>j) for i in e) for e in t];ok=True;break
        if ok:continue
        for j in range(max(r)):
            u=[v-(v>j) for v in r]
            if score(u,h,s,t):r=u;ok=True;break
        if not ok:return r,h,s,t
r,h,s,t=reduce(R,H,S,T)
score(r,h,s,t,True)
for p in permutations(range(len(r))):
    def perm(items):return [items[p.index(i)] for i in range(len(r))]
    h2=[tuple(p[i] for i in e) for e in h]
    t2=[tuple(p[i] for i in e) for e in t]
    if not score(perm(r),h2,perm(s),t2):
        print('relabel tie improvement',p);break
else:print('robust to index tie')
score([0,0,1,1,1],[(0,2),(0,4),(0,),(1,),(3,)],[False,None,None,False,True],[(0,),(1,)],True)
