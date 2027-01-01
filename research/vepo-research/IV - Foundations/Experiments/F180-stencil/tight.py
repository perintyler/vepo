from check import *
import check
tight=[[(j,a) for j,c,a in row if p[i]==p[j]+4*c-3] for i,row in enumerate(arcs)]
serial={}
low={}
active=set()
stack=[]
groups=[]
def dfs(i):
    tick()
    low[i]=serial[i]=len(serial)
    stack.append(i)
    active.add(i)
    for j,a in tight[i]:
        if j not in serial:
            dfs(j)
            low[i]=min(low[i],low[j])
        elif j in active:low[i]=min(low[i],serial[j])
    if low[i]==serial[i]:
        s=set()
        while True:
            v=stack.pop()
            active.remove(v)
            s.add(v)
            if v==i:break
        if len(s)>1:groups.append(s)
for i in range(len(states)):
    if i not in serial:dfs(i)
print('tight SCCs',list(map(len,groups)))
for S in groups:
    counts=Counter()
    for i in sorted(S):
        x,b=states[i]
        for j,a in tight[i]:
            if j in S:
                counts[p[i]%4,x[:2]==('A','B') and a=='C']+=1
                if len(S)<=25:print(i,''.join(x),p[i],a,j)
    print(counts)
print('units',check.units)
