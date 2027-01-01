from collections import deque, Counter
from itertools import combinations
from pathlib import Path
from math import comb

count=0
def tick():
    global count
    assert count<350000
    count+=1

def step(state,op):
    a,h,q=state
    if op in ('S','F'):
        if q==-1: return state,1
        if op=='S': return ((a,0,-1) if q==0 else state),2
        return (a,h,max(q-1,0)),0
    bit=1<<op
    if q==-1: return (a^bit,0,-1),None
    if a&bit: return (a^bit,h&~bit,q+bool(h&bit)),None
    return (a|bit,h|bit if q else h,max(q-1,0)),None

def play(s,ops):
    obs=[]
    for op in ops:
        s,label=step(s,op)
        if label is not None:obs.append(label)
    return s,obs

def run(m,d):
    ops=['F','S',*range(m)]
    queue=deque([((0,0,d),0)])
    dist={}
    while queue:
        s,i=queue.popleft()
        if s in dist: continue
        tick()
        dist[s]=i
        for op in ops: queue.append((step(s,op)[0],i+1))
    colors={s:s[0] for s in dist}
    while True:
        seen={}
        nxt={}
        for s in dist:
            key=(colors[s],tuple((z,colors[t]) for t,z in (step(s,o) for o in ops)))
            nxt[s]=seen.setdefault(key,len(seen))
        if len(seen)==len(set(colors.values())):break
        colors=nxt
    assert len(seen)==len(dist)
    shortest=[]
    for a in range(1<<m):
        p=a.bit_count()
        states=[s for s in dist if s[0]==a]
        assert len(states)==1+sum(comb(p,r)*(1+min(d-r,m-p if r<p else d)) for r in range(min(d,p)+1))
        for s,t in combinations(states,2):
            tick()
            q=min(s[2],t[2])
            if q<0: w=['F']
            elif s[2]!=t[2]:w=['F']*q+['S','F']
            else:
                w=[(s[1]^t[1]).bit_length()-1]+['F']*q+['S','F']
                if s[1].bit_count()==t[1].bit_count():
                    shortest.append(max(dist[s],dist[t])+len(w))
            assert play(s,w)[1]!=play(t,w)[1]
    if d and m>=2:assert min(shortest)==d+4
    else:assert not shortest
    return len(dist)

for m in range(6):
    print(m,[run(m,d) for d in range(7)])
print(6,2,run(6,2))
print('state and pair checks',count)
for w in ([0,1,2,0,'S','S'],[0,1,2,2,'S','S'],['F','F',0,0,'S','S'],[0,'F','F',0,'S','S']):
    print(w,play((0,0,2),w)[1])

base=Path(__file__).resolve().parents[3]/'Joint Experiments/20261219-r18-peer-view-buffer/evidence'
for src in ['configured.log','configured-repeat.log']:
    lines=(base/src).read_text().splitlines()
    for lane,ops in [('shared-live',[0]),('shared-dropped',[0,0]),('separate-live',[])]:
        state,labels=play((0,0,2),ops+['F','S','S','F'])
        prefix='peer-view lane='+lane
        assert lines.count(prefix+' restored_objects='+','.join(map(str,labels[1:3])))==1
        if 'repeat' in src:
            assert lines.count(prefix+' second_hold_leaf_returned='+str(bool(labels[-1])).lower())==1
            assert lines.count(prefix+' fresh_restored_objects=2')==1
        print(src,lane,labels)

