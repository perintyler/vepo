from math import comb
from itertools import product
from collections import deque

checks=0
def tick():
    global checks
    assert checks<440000
    checks+=1

def step(s,o,model='T'):
    a,h,x=s
    if o in ('F','S'):
        if x<0:return s,1
        if o=='F':return (a,h,x>>1 if model=='T' else max(0,x-1)),0
        rejects=x&1 if model=='T' else x
        return (s if rejects else (a,0,-1)),2
    b=1<<o
    if x<0:return (a^b,0,-1),None
    if a&b:
        x=(2*x if model=='T' else x)+bool(h&b)
        return (a^b,h&~b,x),None
    if model=='T':
        take=x&2
        x=(x&1)|((x>>2)<<1)
    else:
        take=x>(model=='R')
        x-=take
    return (a|b,h|b if take else h,x),None

def verify(d,m):
    ops=['F','S',*range(m)]
    todo=deque([(0,0,(1<<d)-1)])
    graph={}
    while todo:
        s=todo.popleft()
        if s in graph:continue
        tick()
        a,h,x=s
        if x>=0:
            n=h.bit_count()+x.bit_count()
            z=a.bit_count()+x.bit_length()
            assert n<=d and (z<=m+1 or z==n)
        graph[s]=[step(s,o) for o in ops]
        todo.extend(t for t,_ in graph[s])
    expected=1+sum(comb(m+1,k) for k in range(min(m+1,d)+1))+max(0,d-m-1)
    assert len(graph)==(1<<m)*expected
    color={s:s[0] for s in graph}
    while True:
        codes={}
        nxt={}
        for s,v in graph.items():
            key=color[s],tuple((color[t],res) for t,res in v)
            nxt[s]=codes.setdefault(key,len(codes))
        if len(codes)==len(set(color.values())):break
        color=nxt
    assert len(codes)==len(graph)
    return expected

def traces(word):
    out=[]
    for model in 'GRT':
        s=(0,0,3 if model=='T' else 2)
        labels=[]
        for op in word:
            s,z=step(s,op,model)
            if z is not None:labels.append(z)
        out.append(tuple(labels))
    return out

for m in range(8):
    print(m,[verify(d,m) for d in range(10)])
print('states',checks)
for w in ([0,'F','S','S','F'],[0,0,'F','S','S','F'],['F','S','S','F'],[0,1,'S',1,'S','S'],['F',0,'S',0,'S','S']):
    print(w,traces(w))
for ops in (['F','S',0],['S',0,1],['F','S',0,1]):
    cnt=[0]*7
    for n in range(7):
        for w in product(ops,repeat=n):
            tick()
            cnt[n]+=len(set(traces(w)))==3
    print(ops,cnt)
    assert sum(cnt[:-1])==0 and cnt[6]>0
print('total',checks)
