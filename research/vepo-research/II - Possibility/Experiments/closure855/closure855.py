from ladder853 import *
from collections import Counter
E=Path(__file__).parent

def closure(rows,V,w):
    mapping={i:i for i in V}
    fixed=set()
    for _ in range(40):
        w.charge('passes',1)
        new,n,f,m=reduce_formula(rows,V,w)
        nxt={}
        for i,r in mapping.items():
            if abs(r) in m:
                nxt[i]=m[abs(r)]*(1 if r>0 else -1)
            else:
                assert r in f or -r in f
                fixed.add(i if r in f else -i)
        if n==V and new==rows:return new,n,fixed,nxt
        mapping=nxt
        V,rows=n,new
    raise OverflowError('closure passes')

def unconditional(s,t,H,obs,w):
    rows,G,f,rep=closure(H,set(s),w)
    X,Y=[closure(set(H)|signed(obs,labels(x,obs)),set(s),w)[2] for x in [s,t]]
    changes=set(map(abs,X&{-i for i in Y}))
    counts=Counter(abs(j) for i,j in rep.items())
    assert changes<=set(rep)
    return max([counts[abs(rep[i])] for i in changes]+[0])

def lifetime(s,t,H,w):
    fields=set(s)
    if len(fields)>8192:raise OverflowError('coordinates')
    pins={(i if s[i] else -i,) for i in fields if s[i]==t[i]}
    rows,V,fixed,rep=closure(set(H)|pins,fields,w)
    assert set(rep)=={i for i in fields if s[i]!=t[i]}
    groups=defaultdict(list)
    initial={}
    for i,r in rep.items():
        groups[abs(r)].append(i)
        assert initial.setdefault(abs(r),s[i]==(r>0))==(s[i]==(r>0))
    assert V==groups.keys()
    rules=[]
    for c in rows:
        w.charge('rules',len(c),2000000)
        pos=frozenset(abs(j) for j in c if initial[abs(j)]!=(j>0))
        neg=frozenset(abs(j) for j in c if initial[abs(j)]==(j>0))
        assert pos and neg and not pos&neg
        rules.append((neg,pos))
    return dict(groups),rules

def schedule(groups,rules,w):
    remaining=set(groups)
    edges=[[],[]]
    risk=0
    while remaining:
        choices=[]
        for side in [0,1]:
            need,win=Counter(),Counter()
            locked=set()
            w.charge('scan_life',len(remaining)+sum(len(a)+len(b) for a,b in rules))
            for pair in rules:
                a,b=pair[side],pair[1-side]
                if len(a)==1:locked.update(a)
                need.update(a)
                win.update(b)
            choices.extend((need[i],-win[i],i,side) for i in remaining-locked)
        if not choices:return None,risk
        n,_,i,k=min(choices)
        risk+=int(n!=0)
        remaining.remove(i)
        edges[k].append(sorted(groups[i]))
        rules=[(a-{i},b-{i}) for a,b in rules if i not in (a,b)[1-k]]
    return edges[0]+edges[1][::-1],risk

def verify(s,t,H,steps,w):
    a=s
    cost=sum(1+len(c) for c in H)
    for g in steps:
        w.charge('verify',cost+len(s))
        a=toggle(a,g)
        assert valid(a,H)
    assert a==t and sum(map(len,steps))==sum(s[i]!=t[i] for i in s)

def run(s,t,H,w):
    assert valid(s,H) and valid(t,H)
    groups,rules=lifetime(s,t,H,w)
    steps,risk=schedule(groups,rules,w)
    if steps is not None:verify(s,t,H,steps,w)
    return dict(peak=max(map(len,groups.values()),default=0),arities=dict(Counter(len(a)+len(b) for a,b in rules)),risk=risk,steps=steps)

if __name__=='__main__':
    prior={(r['key'],r['tag']):r for r in map(json.loads,(E.parent/'ladder853/main.log').read_text().splitlines())}
    for k,tag,x,y,obs,H,d,A,L,C in records():
        w=Budget()
        out=dict(key=k,tag=tag,d=d,work=w,global_bound=prior[k,tag]['lower'])
        out["bound"]=unconditional(x,y,H,obs,w)
        for name,s,t in [('direct',A,C),('before',A,L),('after',L,C)]:
            try:out[name]=run(s,t,H,w)
            except OverflowError as e:out['unknown']=str(e)
        print(json.dumps(out,sort_keys=True),flush=True)
