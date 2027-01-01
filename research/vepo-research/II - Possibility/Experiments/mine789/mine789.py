from structure788 import *
from collections import defaultdict
from itertools import combinations,product as cartesian
import sys

def scopes(rows,visible,w):
    adj=defaultdict(set)
    for r in rows:
        w.charge('incidence',len(r),2000000)
        for t in r:adj[abs(t)].add(r)
    groups=[]
    seen=set()
    for q in sorted(rows,key=lambda r:tuple(sorted(r))):
        if q in seen:continue
        vs=set()
        part=set()
        stack=[q]
        while stack:
            r=stack.pop()
            if r in seen:continue
            seen.add(r)
            part.add(r)
            for t in r:
                k=abs(t)
                if k in vs:continue
                vs.add(k)
                if k not in visible:stack.extend(adj[k])
        groups.append((part,vs))
    members=defaultdict(list)
    pairs=set()
    for idx,(_,vs) in enumerate(groups):
        scope=vs&visible
        for k in scope:members[k].append(idx)
        if len(vs)>12:
            w.charge('omitted_incidence_pairs',len(scope)*(len(scope)-1)//2)
            continue
        for pair in combinations(sorted(scope),2):
            w.charge('pair_offers',1)
            if pair not in pairs:w.charge('distinct',1,100000-len(visible))
            pairs.add(pair)
    for target in [(i,) for i in sorted(visible)]+sorted(pairs):
        w.charge('live',1)
        vs=set(target)
        ids=set()
        for k in target:ids.update(members[k])
        for idx in ids:
            vs.update(groups[idx][1])
            if len(vs)>12:break
        if len(vs)>12:
            w.charge('wide'+str(len(target)),1)
            continue
        local=set()
        for idx in ids:local.update(groups[idx][0])
        yield target,local,vs

def rules(rows,visible,signs,cost,chunks,w):
    times=Counter(map(abs,signs.values()))
    bills=Counter()
    for k,t in signs.items():bills[t]+=chunks[k][2]
    out={}
    for target,local,vs in scopes(rows,visible,w):
        w.charge("tested"+str(len(target)),1)
        budget=(1<<len(vs))*sum(map(len,local))
        if w['tests']+budget>24000000:
            w.charge('refused',1)
            continue
        w.charge('tests',budget,24000000)
        inner=(vs-visible)|set(target)
        outside=vs-inner
        order=sorted(vs)
        table=defaultdict(dict)
        for assignment in cartesian((False,True),repeat=len(order)):
            truth={k if v else -k for k,v in zip(order,assignment)}
            if not all(q&truth for q in local):continue
            ctx=frozenset(t for t in truth if abs(t) in outside)
            x=tuple(k if k in truth else -k for k in target)
            value=sum(cost[t] for t in truth if abs(t) in inner)
            row=table[x]
            row[ctx]=min(value,row.get(ctx,value))
        for x,row in table.items():
            y=tuple(-k for k in x)
            if y not in table:continue
            if not all(table[y].get(k)==v for k,v in row.items()):continue
            saving=sum(bills[t]-bills[-t] for t in x)
            equal=len({times[k] for k in target})==1
            out[x]=(saving,equal,len(row),len(table[y]))
    return out

def run(name):
    args,rows,vis,s,cost,w=inspect(name)
    laws=rules(rows,vis,s,cost,args[-1],w)
    cuts={x for x,(d,eq,_,_) in laws.items() if d>0 and eq}
    target=tuple(sorted([s[1459],-s[1464]],key=abs))
    print('mined',name,len(vis),len(laws),len(cuts),dict(Counter(map(len,cuts))),len({tuple(map(abs,x)) for x in cuts}),laws.get(target))
    print('work',dict(w))
    print('laws',sorted(laws.items()))
    print('cuts',sorted(cuts))
if __name__=='__main__':run(sys.argv[1])
