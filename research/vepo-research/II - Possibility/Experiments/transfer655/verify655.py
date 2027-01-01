from collections import Counter,defaultdict
from itertools import product
from types import SimpleNamespace
from data647 import data
from repair_cover import threats,propagate,leq
from repair_rules import scope,toggled
from price_pruning import TRUE,refuted
from repair_frontier import Frontier,Work
from repair_relation import transversals

class Decline(Exception):pass
def need(b,*why):
    if not b:raise Decline(why)
def key(chunks):
    d=defaultdict(list)
    for p,j,r,g,n,_ in chunks:
        if abs(g)!=TRUE:d[abs(g)].append((p,j,g>0,n))
    return {i:tuple(sorted(desc)) for i,desc in d.items()}

def naming(first,second):
    a,b=key(first),key(second)
    rev={v:i for i,v in b.items()}
    need(len(b)==len(rev),'ambiguous')
    def name(i):
        need(i in a and a[i] in rev,'missing',i)
        return rev[a[i]]
    return name

def rename(engine,name):
    def sign(t):return t if abs(t)==TRUE else name(abs(t))*(1 if t>0 else -1)
    def row(r):return tuple(sign(t) for t in r)
    def region(gs):return tuple(map(row,gs))
    out=[]
    for ix in engine._indices:
        tab={region(bad):[(frozenset(map(name,S)),region(L),[(p,row(r),n) for p,r,n in T]) for S,L,T in choices] for bad,choices in ix.table.items()}
        out.append(SimpleNamespace(guards=list(region(ix.guards)),table=tab))
    return out

def y(t):return t if abs(t)==TRUE else t+(TRUE if t>0 else -TRUE)
def relation(F,G,D):
    paired=F+[tuple(map(y,row)) for row in F+G]
    for r in D.values():
        for t in r:
            paired.append((*(-v for v in r),y(t)))
            paired.append((*(-y(v) for v in r),t))
    return paired

class Batch:
    def __init__(self,C):
        self.rows=C
        self.groups=defaultdict(dict)
    def ask(self,pins,extra=()):
        groups=self.groups[tuple(map(tuple,extra))]
        key=tuple(sorted(set(pins)))
        if key not in groups:groups[key]=[None]
        answer=groups[key]
        return lambda:answer[0]
    def solve(self,w):
        for extra,group in self.groups.items():
            need(len(group)<=4096,'wide')
            w.charge('packed',len(group),200000)
            for cell,b in zip(group.values(),refuted(self.rows+list(extra),list(group),w),strict=True):
                cell[0]=b

def verify(plan,F,G,D,K,w):
    need(all(n>=0 for p,r,n in K),'negative')
    need(all(type(t) is int and 0<abs(t)<=TRUE for r in [*F,*G,*D.values(),*(r for p,r,n in K)] for t in r),'variables')
    post=F+G
    old=Batch(F)
    final=Batch(post)
    joint=Batch(None)
    valid=[]
    obligations=[]
    represented=[g for ix in plan for g in ix.guards]
    need(all(g in G for g in represented),'guards')
    valid.extend(('missing guard',old.ask([-t for t in g])) for g in G if g not in represented)
    local=[]
    owner={}
    used=set()
    for j,ix in enumerate(plan):
        P=set().union(*(scope(g) for g in ix.guards))
        P.update(i for options in ix.table.values() for S,L,T in options for i in S)
        need(owner.keys().isdisjoint(P),'shared bit')
        for i in P:owner[i]=j
        local.append((P,[],{},[]))
    for k,rows in enumerate([post,list(D.values()),[r for p,r,n in K]]):
        for i,r in enumerate(rows):
            w.charge('incidence',len(r))
            groups={owner[z] for z in scope(r) if z in owner}
            need(len(groups)<=1,'joint',k,r)
            for j in groups:
                P,C,obs,terms=local[j]
                if k==0:C.append(r)
                if k==1:obs[i]=r
                if k==2:terms.append(K[i])
    for ix,(P,C,obs,terms) in zip(plan,local,strict=True):
        paths={p for p,r,n in terms}
        need(used.isdisjoint(paths),'shared path')
        used.update(paths)
        for flags in product([False,True],repeat=len(ix.guards)):
            bad=tuple(g for g,b in zip(ix.guards,flags) if b)
            base={-t for g in bad for t in g}
            passing=[g for g in ix.guards if g not in bad]
            if bad not in ix.table:
                valid.append(('domain',old.ask(base,passing)))
                continue
            entries=ix.table[bad]
            if not bad:
                need(entries==[(frozenset(),(),[])],'identity')
                continue
            X=propagate(F+passing,base,w)
            if X is None:continue
            for S,L,T in entries:
                need(all(scope(g)&S for g in bad),'missed guard')
                extra=passing+[tuple(-t for t in r) for r in L if len(r)!=1]
                pins=base|{-r[0] for r in L if len(r)==1}
                Z=propagate(F+extra,pins,w) if L else X
                if Z is None:continue
                valid.extend((('validity',sorted(S),r),old.ask(pins|set(r),extra)) for _,r,_ in threats(C,obs,S))
                def simple(items):
                    return Counter((p,tuple(sorted(set(r)-Z)),n) for p,r,n in items if all(-t not in Z for t in r))
                raw=[(p,s,n) for p,r,n in terms if not S.isdisjoint(scope(r)) for s in (r,toggled(r,S))]
                need(simple(raw)==simple(T),'price',sorted(S))
            signs={abs(t):-t for t in base}
            for H in sorted(transversals(bad,w),key=sorted):
                hit={signs[i] for i in H}
                forced={abs(t):final.ask(hit|{t}) for t in X if abs(t) in P}
                candidates=[]
                for S,L,T in entries:
                    checks=[]
                    for r in L:
                        if any(set(q)<=X|set(r) and any(-t in hit for t in q) for q in obs.values()):
                            w['caller']+=1
                        else:checks.append(joint.ask(tuple(base)+tuple(map(y,hit))+tuple(r),passing))
                    upper=(len(S),len({p for p,r,n in T}),sum(n for p,r,n in T))
                    persist=[final.ask(hit|{-t}) for p,r,n in terms if not S.isdisjoint(scope(r)) and
                             all(-a not in X for a in toggled(r,S)) for t in r if abs(t) not in S and t!=TRUE]
                    candidates.append((S,checks,upper,persist))
                w.charge("obligations",len(candidates)+1,200000)
                obligations.append((bad,H,terms,forced,candidates))
    old.solve(w)
    for why,proved in valid:need(proved(),why)
    final.solve(w)
    if joint.groups:
        joint.rows=relation(F,G,D)
        joint.solve(w)
    for bad,H,terms,forced,candidates in obligations:
        M={i for i,q in forced.items() if q()}
        need(H<=M,'hit')
        change=[(p,n) for p,r,n in terms if (len(r)==1 and abs(r[0]) in M) or (len(r)==2 and TRUE in r and scope(r)&M)]
        lower=(len(M),len({p for p,n in change}),sum(n for p,n in change))
        for S,checks,upper,persist in candidates:
            if not all(q() for q in checks):continue
            if leq(upper,lower) and upper!=lower:
                w['strict']+=1
                break
            if S<=M and all(q() for q in persist):
                w['subset']+=1
                break
        else:raise Decline(('uncovered',bad,sorted(H),sorted(M),lower))
    return True

def chunks(raw):return [(p,(r,g),n) for p,j,r,g,n,_ in raw]
if __name__=='__main__':
    docs={p[1:]:[F,G,D,K] for p,V,F,G,D,K in data() if p[0]==16}
    for k,(F,G,D,K) in docs.items():
        engine=Frontier(F,G,D,chunks(K))
        print("compile",k,dict(engine.work))
        for target in [(8-k[0],k[1]),(8-k[0],1-k[1])]:
            f,g,d,t=docs[target]
            w=Work()
            try:
                idx=rename(engine,naming(K,t))
                result=verify(idx,f,g,d,chunks(t),w)
                print("transfer",k,target,result,dict(w))
            except (Decline,OverflowError) as exc:print("unknown",k,target,exc,dict(w))
