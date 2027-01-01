from collections import Counter,defaultdict
from bisect import bisect_left,insort
from itertools import accumulate

def levels(a,b):
    columns=defaultdict(list)
    for j,t in enumerate(b,1):
        columns[t].append(j)
    rows=[[(i,j) for j in columns[t]] for i,t in enumerate(a,1)]
    def ranks(rev):
        tails=[]
        result={}
        for row in reversed(rows) if rev else rows:
            for p in row if rev else reversed(row):
                y=-p[1] if rev else p[1]
                j=bisect_left(tails,y)
                result[p]=j+1
                tails[j:j+1]=[y]
        return result
    L,R=ranks(False),ranks(True)
    n=max(L.values(),default=0)
    groups=[[] for _ in range(n+2)]
    for p,l in L.items():
        if l+R[p]==n+1:
            groups[l].append(p)
    groups[0]=[(0,0)]
    groups[-1]=[(len(a)+1,len(b)+1)]
    return groups

def earlier(a):
    prev={}
    out=[0]
    for i,t in enumerate(a,1):
        out.append(prev.get(t,0))
        prev[t]=i
    return out+[0]

def coefficient(key,zeros,offset):
    span=sum(key)
    target=span-abs(offset)
    if target<0 or target%2:
        return 0
    goal=target//2
    dp=Counter({0:1})
    for w in key:
        if w>goal:
            break
        dp.update({v+w:z for v,z in dp.items() if v+w<=goal})
    return dp[goal]<<zeros

def optimize(a,b,C,width=lambda t:1,target=None):
    levelsAB=levels(a,b)
    A,B=[list(accumulate(map(width,s),initial=0)) for s in (a,b)]
    if target is None:
        target=A[-1]
    U,V=earlier(a),earlier(b)
    chart={(0,0):{():(0,None)}}
    for layer in levelsAB[1:]:
        nxt={}
        for i,j in layer:
            cell={}
            for (u,v),options in chart.items():
                if not U[i]<=u<i or not V[j]<=v<j:
                    continue
                w=abs(A[i-1]-A[u]-B[j-1]+B[v])
                for key,(old,path) in options.items():
                    score=old
                    if w:
                        k=list(key)
                        insort(k,w)
                        k=tuple(k)
                    else:
                        k=key
                        score+=int(i-u>1 or j-v>1)
                    if k not in cell or score>cell[k][0]:
                        cell[k]=(score,((i,j),path))
                    C['trials']+=1
            if cell:
                nxt[i,j]=cell
                C['cells']+=len(cell)
        chart=nxt
    table=next(iter(chart.values()))
    C['profiles']+=len(table)
    offset=2*target-A[-1]-B[-1]
    value,k=max((coefficient(key,z,offset),key) for key,(z,path) in table.items())
    path=table[k][1][1]
    chain=[]
    while path:
        (i,j),path=path
        chain.append((i-1,j-1))
    return value,chain[::-1]
