from choice354 import *
from line_edits import _HEAD,_USE,_lines
from functools import cache
import audit351
def observe(A,B,w):
    @cache
    def scan(p,buf):
        w.charge('scanned',len(buf))
        sites=[];uses=set()
        for line in _lines(buf):
            heads={m.start(1)for m in _HEAD.finditer(line)}
            for m in _USE.finditer(line):
                if m.start(1)in heads:sites.append((m[1],p,line))
                else:uses.add((m[1],p,line))
        return sites,uses,list(targets(p,buf))
    def info354(state,names,w):
        decl=defaultdict(list);uses=set();prefix=set();unbound=0
        table=modules(state)
        for p,buf in state.items():
            sites,items,choices=scan(p,buf)
            w.charge('cumulative',len(buf),1024**3)
            w.charge('occurrences',len(sites)+len(items))
            for n,q,line in sites:decl[n].append((q,line))
            uses.update(items)
            for choice in choices:unbound+=sum(bool(state.get(q))for q in choice)!=1
            if p in table.values():
                key=p,buf
                if key not in seen:seen[key]=list(records(p,buf,names))
                prefix.update(seen[key])
        return decl,uses,prefix,table,unbound
    seen={}
    audit351.info=info354
    return audit351.observer(A,B,w)
def frames(P,X,T,t):
    last={}
    for k in range(-1,max(t.values())+1):
        for i in (range(len(P))if k<0 else {X[v-1]for v in t if t[v]==k}):
            b=b''.join(chunk for g,chunk in T[i]if not g or ((t[abs(g)]<=k)==(g>0)))
            if k>=0:assert b!=last.get(P[i],b'')
            if b:last[P[i]]=b
            else:last.pop(P[i],None)
        yield dict(last)
def audit(A,B,P,X,T,t):
    assert max(t.values())<200
    w=Work();check=observe(A,B,w)
    prior=None;costs=[]
    for k,state in enumerate(frames(P,X,T,t)):
        if not k:assert state==A
        else:
            changes=[p for p in P if prior.get(p)!=state.get(p)]
            assert 0<len(changes)<=2
            costs.append((len(changes),sum(len(state.get(p,b''))for p in changes)))
        bad=check(state)
        assert not any(bad),(k,bad)
        prior=state
    assert state==B
    print("verified",len(costs),sum(v for v,b in costs),max(v for v,b in costs),sum(b for v,b in costs),max(b for v,b in costs),w)
if __name__=='__main__':
    A,M,B=load(sys.argv[1]);P,V,S,C,Q=structure(A,B,Work())
    X,T,R=stage(A,B,P,V,S,C,13,Work())
    t=make(X,R)
    print("times",json.dumps(list(t[i]for i in range(1,len(X)+1)),separators=(',',':')),flush=True)
    audit(A,B,P,X,T,t)
