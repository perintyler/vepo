from math import comb
from itertools import combinations,combinations_with_replacement
from functools import lru_cache
from collections import Counter
import sys
left=400000
def pay(n=1):
    global left
    if n>left:raise RuntimeError
    left-=n

@lru_cache(None)
def profile(m):
    pay(m+1)
    w=0
    row=[]
    for h in range(m,-1,-1):
        w+=comb(m,h)
        row.append(w)
    return row[::-1]

def opt(front,p):
    pay(len(front))
    hist=Counter(front)
    a=[0]*(max(front,default=-1)+1)
    for m,num in hist.items():
        pay(m+1)
        for h,t in enumerate(profile(m)):a[h]+=num*t
    pay(len(a))
    return max((h+(w+p-1)//p for h,w in enumerate(a)),default=0)

def children(m,length):
    assert 0<=length<=m
    return range(m-length,m)

def after(front,ids,lengths):
    pay(len(front)+sum(lengths))
    work=list(front)
    for i in ids:work[i]=-1
    for i,l in zip(ids,lengths):work.extend(children(front[i],l))
    return tuple(sorted(x for x in work if x>=0))

@lru_cache(None)
def minimax(front,p):
    pay()
    if not front:return 0
    nxt=set()
    for k in range(1,min(p,len(front))+1):
        for ids in combinations(range(len(front)),k):
            nxt.add(after(front,ids,[front[i] for i in ids]))
    return 1+min(minimax(g,p) for g in nxt)

def run(front,p,small=False,policy='full'):
    times=[]
    n=0
    while front:
        ids=list(range(min(p,len(front))))
        if not small:ids=[len(front)-1-i for i in ids]
        chosen=[front[i] for i in ids]
        lengths=[m if policy=='full' else min(1,m) if policy=='comb' else max(m-2,0) for m in chosen]
        t=opt(front,p)
        front=after(front,ids,lengths)
        n+=len(ids)
        times.append(len(ids))
        if not small:
            next_t=opt(front,p)
            assert next_t<=t-1
            if policy=='full':assert next_t==t-1
    return len(times),n,times

print(sys.version)
num=0
for k in range(1,4):
    for fr in combinations_with_replacement(range(4),k):
        if sum(1<<m for m in fr)>9:continue
        for p in range(1,4):
            assert minimax(fr,p)==opt(fr,p)==run(fr,p)[0]
            num+=1
print('frontiers',num,'dp states',minimax.cache_info().currsize,'paid',400000-left)
for d,p in [(0,1),(4,1),(5,3),(6,4),(7,7),(8,8),(9,64),(10,32),(10,256)]:
    t=opt((d,),p)
    a,n,waves=run((d,),p)
    b,nn,_=run((d,),p,True)
    levels=sum((comb(d,j)+p-1)//p for j in range(d+1))
    assert t==a<=min(b,levels) and n==nn==1<<d
    c,l,_=run((d,),p,False,'comb')
    r,s,_=run((d,),p,False,'short')
    assert c==l==d+1
    print('d',d,'P',p,'work',n,'largest',a,'smallest',b,'levels',levels,'comb',c,'short',r,s,'first',waves[:4])
print('charges',400000-left)

