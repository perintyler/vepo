from collections import Counter,defaultdict
from random import Random
from itertools import product

def partition(a,b):
    while a<b:
        length=1<<((b-a).bit_length()-1)
        if a:length=min(length,a&-a)
        yield a,length
        a+=length

def compile_index(word,masks,cap,work):
    n=len(word)
    assert n==len(masks) and all(m&(1<<x) for m,x in zip(masks,word))
    labels=sorted(set(masks))
    by={x:frozenset(m for m in labels if m>>x&1) for x in set(word)}
    base=[by[x] for x in word]
    work['maximum']=max(map(len,base))
    levels={1:(masks,base)}
    b=2
    while b<=n:
        h=b//2
        parts,earlier=levels[h]
        states={}
        targets=[]
        for i in range(n//b):
            key=parts[2*i],parts[2*i+1]
            targets.append(states.setdefault(key,len(states)))
        dl=Counter(x for x,y in states)
        dr=Counter(y for x,y in states)
        adj=[defaultdict(list),defaultdict(list)]
        for (x,y),z in states.items():
            if dl[x]<=dr[y]: adj[0][x].append((y,z))
            else: adj[1][y].append((x,z))
        choices=[]
        for i in range(n-b+1):
            left,right=earlier[i],earlier[i+h]
            cart=len(left)*len(right)
            scan=sum(len(adj[0][v]) for v in left)+sum(len(adj[1][v]) for v in right)
            work['list_visits']+=len(left)+len(right)
            work['cartesian']+=cart
            if work['pairs']+min(scan,cart)>cap:
                work['aborted']+=1
                return None
            work['pairs']+=min(scan,cart)
            if cart<=scan:
                found=frozenset(states[a,z] for a in left for z in right if (a,z) in states)
            else:
                found=frozenset(e for side,own,other in [(0,left,right),(1,right,left)]
                                for v in own for u,e in adj[side][v] if u in other)
            choices.append(found)
            work['maximum']=max(work['maximum'],len(found))
            work['members']+=len(found)
        levels[b]=targets,choices
        b*=2
    return levels

def query(word,masks,index,i,j,length,w):
    assert 0<=i<=len(word)-length and 0<=j<=len(masks)-length
    if index is None:
        for d in range(length):
            w['fallback']+=1
            if not masks[j+d]>>word[i+d]&1:return False
        return True
    for start,b in partition(j,j+length):
        targets,choices=index[b]
        w['query']+=1
        if targets[start//b] not in choices[start-j+i]:return False
    return True

