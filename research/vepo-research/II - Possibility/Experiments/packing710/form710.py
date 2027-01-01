from cert709 import *
from price_pruning import refuted

def form(x,B,F,D,K,w):
    avail=x.keys()-{abs(a) for path,(a,b),n in K}-{abs(t) for q in D.values() for t in q}
    watchers=defaultdict(set)
    for p,(a,b),n in K:
        if abs(b) in avail:watchers[abs(b)].add(a)
    opts=[(a,b,r) for r in sorted(F-B) for a,b in combinations(sorted(t for t in r if abs(t) in watchers),2) if abs(a)!=abs(b)]
    old=refuted(sorted(B),[tuple(-t for t in r) for a,b,r in opts],w)
    left=refuted(sorted(F),[(a,-b) for a,b,r in opts],w)
    right=refuted(sorted(F),[(-a,b) for a,b,r in opts],w)
    viable=[z for z,h,j,l in zip(opts,old,left,right) if not(h or j or l)]
    names=iter(range(max(x)+1,TRUE))
    selectors={next(names):z for z in viable}
    incident=defaultdict(list)
    rows=set()
    def add(q):
        q=set(q)-{-TRUE}
        if TRUE not in q and not any(-t in q for t in q):rows.add(tuple(sorted(q)))
    for r in B:add(r)
    cover=defaultdict(set)
    for p,(a,b,r) in selectors.items():
        for t in r:add((-p,-t))
        for i in (abs(a),abs(b)):incident[i].append(p)
        cover[tuple(sorted([a,b]))].add(p)
        cover[tuple(sorted([-a,-b]))].add(p)
    good={}
    for i,ps in incident.items():
        flag=next(names)
        for p,q in combinations(ps,2):add((-p,-q))
        for p in ps:add((-p,flag))
        add([-flag]+ps)
        add([-flag]+list(watchers[i]))
        for t in (i,-i):
            k=next(names)
            add((-k,t));add((-k,-flag));add((k,-t,flag))
            good[t]=k
    for r in F:
        if TRUE in r or any(-t in r for t in r):continue
        add([good.get(t,t) for t in r]+[p for e in combinations(sorted(r),2) for p in cover.get(e,[])])
    w.charge('cnf',sum(map(len,rows)),2000000)
    return selectors,sorted(rows)
def graph(opts,rows,w):
    # All positive single selector assumptions, simultaneous bit lanes.
    from collections import deque
    keys=list(opts)
    units,_=simplify_units(rows,w)
    known=defaultdict(int)
    mask=(1<<len(keys))-1
    for q in units:known[q]=mask
    for j,p in enumerate(keys):known[p]|=1<<j
    bad=0
    for p in keys:bad|=known[p]&known[-p]
    todo=deque(range(len(rows)))
    pending=set(todo)
    watch=defaultdict(list)
    for j,r in enumerate(rows):
        for t in r:watch[-t].append(j)
    while todo:
        j=todo.popleft()
        pending.remove(j)
        r=rows[j]
        w.charge('batch',len(r)*((len(keys)+63)//64))
        pre=[mask^bad]
        for t in r:pre.append(pre[-1]&known[-t])
        bad|=pre.pop()
        suffix=mask^bad
        for t,y in zip(reversed(r),reversed(pre)):
            v=y&suffix&~known[t]
            suffix&=known[-t]
            if v:
                bad|=v&known[-t]
                known[t]|=v
                for k in watch[t]:
                    if k not in pending:
                        pending.add(k)
                        todo.append(k)
    live={p for j,p in enumerate(keys) if not bad>>j&1}
    G={p:set() for p in sorted(live)}
    for q in sorted(live):
        for j,p in enumerate(keys):
            if p in live and known[-q]>>j&1:G[p].add(q);G[q].add(p)
    assert not any(i in n for i,n in G.items())
    return G
def cliques(G,order):
    parts=[]
    for i in order:
        for c in parts:
            if c<=G[i]:c.add(i);break
        else:parts.append({i})
    return parts
def pack(G,order):
    s=set()
    for i in order:
        if G[i].isdisjoint(s):s.add(i)
    return s
def input_data():
    args=get()[:5]
    w=Work()
    opts,rows=form(*args,w)
    G=graph(opts,rows,w)
    print('graph',len(opts),len(rows),len(G),sum(map(len,G.values()))//2,dict(w))
    return args,opts,rows,G
if __name__=='__main__':
    args,opts,rows,G=input_data()
    for order in [sorted(G),sorted(G,key=lambda i:len(G[i])),sorted(G,key=lambda i:-len(G[i]))]:
        cs=cliques(G,order)
        print('greedy',len(cs),len(pack(G,order)),Counter(map(len,cs)))
    print('isolated',[(p,opts[p]) for p,s in G.items() if not s][:20])
