"""Independent event stages preserving every universal subsequence requirement."""
from bisect import bisect_left
from collections import Counter


def build(words, work, limit):
    positions=[]
    for word in words:
        index={}
        for j,x in enumerate(word):
            index.setdefault(x,[]).append(j)
        positions.append(index)
    letters=set.intersection(*(set(row) for row in positions))
    queue=[(0,)*len(words)]
    known=set(queue)
    edges={}
    for s in queue:
        work['raw']+=1
        if work['raw']>limit:
            raise OverflowError('state limit')
        row={}
        for x in letters:
            target=[]
            for i,idx in zip(s,positions):
                p=idx[x]
                j=bisect_left(p,i)
                work['searches']+=1
                if j==len(p):
                    break
                target.append(p[j]+1)
            else:
                u=tuple(target)
                row[x]=u
                if u not in known:
                    known.add(u)
                    queue.append(u)
        edges[s]=row
        work['raw_edges']+=len(row)
    states=[]
    height=[]
    classes={}
    intern={}
    for s in sorted(queue,key=sum,reverse=True):
        row={x:classes[t] for x,t in edges[s].items()}
        key=frozenset(row.items())
        if key not in intern:
            intern[key]=len(states)
            states.append(row)
            height.append(1+max((height[t] for t in row.values()),default=-1))
        classes[s]=intern[key]
    root=classes[queue[0]]
    work.update(min_states=len(states),min_edges=sum(map(len,states)))
    return states,height,root,classes

def cuts(states,height,root,work):
    H=height[root]
    spine=[root]
    while height[spine[-1]]:
        spine.append(max(states[spine[-1]].values(),key=height.__getitem__))
    intervals={}
    letters=[]
    for h,q in enumerate(reversed(spine)):
        for x,t in states[q].items():
            if x not in intervals:
                letters.append(x)
                intervals[x]={}
            bounds=intervals[x].setdefault(t,[h,h])
            assert h==bounds[1] or h==bounds[1]+1
            bounds[1]=h
    onset={x:min(i for i,j in runs.values()) for x,runs in intervals.items()}
    delta=[0]*(H+2)
    def forbid(a,b):
        if a<=b:
            delta[a]+=1
            delta[b+1]-=1
    for q,row in enumerate(states):
        h=height[q]
        for x in letters:
            work['missing_probes']+=1
            if x not in row:
                forbid(onset[x],h)
                break
        for x,t in row.items():
            low=height[t]+1
            if t not in intervals[x]:
                forbid(low,h)
            else:
                i,j=intervals[x][t]
                forbid(low,min(h,i-1))
                forbid(max(low,j+1),h)
    ranks=[]
    count=0
    for h in range(H+1):
        count+=delta[h]
        if not count:
            ranks.append(h)
    assert ranks[0]==0 and ranks[-1]==H
    return ranks[::-1]

def embeds(needle,word):
    it=iter(word)
    return all(x in it for x in needle)


def stages(words,work=None,limit=100000):
    if work is None:
        work=Counter()
    words=list(dict.fromkeys(map(tuple,words)))
    if not words:
        raise ValueError('expected at least one trace')
    states,height,root,classes=build(words,work,limit)
    ranks=cuts(states,height,root,work)
    largest=[[0]*len(words) for _ in range(height[root]+1)]
    for p,q in classes.items():
        group=largest[height[q]]
        for j,v in enumerate(p):
            group[j]=max(group[j],v)
    for h in reversed(range(height[root])):
        for j,v in enumerate(largest[h+1]):
            largest[h][j]=max(largest[h][j],v)
    plan=[]
    for a,b in zip(ranks,ranks[1:]):
        pieces=dict.fromkeys(w[l:r] for w,l,r in zip(words,largest[a],largest[b]))
        minimal=[]
        for u in sorted(pieces,key=len):
            if not any(embeds(v,u) for v in minimal):
                minimal.append(u)
        plan.append(tuple(minimal))
    return tuple(plan),tuple(ranks)
