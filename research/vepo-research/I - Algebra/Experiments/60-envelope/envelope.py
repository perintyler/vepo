from collections import Counter
from itertools import product

def embeds(w,z):
    it=iter(z)
    return all(x in it for x in w)

def finishes(w,z):
    ends=[0]
    p=0
    for x in w:
        while p<len(z) and z[p]!=x:
            p+=1
        if p==len(z):
            break
        p+=1
        ends.append(p)
    return ends

def may(words,work):
    # f[i][j][p] lower bound on prefix j when prefix i length p
    f=[[[len(y)+1]*(len(x)+1) for y in words] for x in words]
    for z in words:
        ends=[finishes(w,z) for w in words]
        starts=[[len(z)-i for i in finishes(w[::-1],z[::-1])] for w in words]
        for i,events in enumerate(ends):
            for j,back in enumerate(starts):
                row=f[i][j]
                p=len(back)-1
                for k,e in enumerate(events):
                    while back[p]<e:
                        p-=1
                        work['shifts']+=1
                    row[k]=min(row[k],len(words[j])-p)
                    work['pairs']+=1
    return f

def ok(bounds,cut):
    return all(cut[j]>=row[cut[i]] for i,t in enumerate(bounds) for j,row in enumerate(t))

def maxima(X):
    return {x for x in X if not any(len(y)>len(x) and embeds(x,y) for y in X)}

def prime(words):
    # Input distinct maximal words. Exact prefix code factorization.
    trie=[{}]
    visits=[0]
    for w in words:
        q=0
        visits[0]+=1
        for x in w:
            if x not in trie[q]:
                trie[q][x]=len(trie)
                trie.append({})
                visits.append(0)
            q=trie[q][x]
            visits[q]+=1
    classes=[0]*len(trie)
    count=Counter()
    intern={}
    for q in reversed(range(len(trie))):
        key=frozenset((x,classes[t]) for x,t in trie[q].items())
        cls=intern.setdefault(key,len(intern))
        count[cls]+=visits[q]
        classes[q]=cls
    cuts=[]
    for w in words:
        line=[0]
        q=0
        for i,x in enumerate(w,1):
            q=trie[q][x]
            if count[classes[q]]==len(words):
                line.append(i)
        cuts.append(line)
    assert len(set(map(len,cuts)))==1
    return list(zip(*cuts))

def slices(words,cuts):
    return [{w[i:j] for w,i,j in zip(words,a,b)} for a,b in zip(cuts,cuts[1:])]

def recombine(words,cuts):
    return {''.join(x) for x in product(*slices(words,cuts))}
