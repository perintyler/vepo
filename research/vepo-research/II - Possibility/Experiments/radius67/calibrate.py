from count import *
INF=float('inf')
def sub(m):
    i=m
    while True:
        yield i
        if not i: return
        i=(i-1)&m

def calibrate(members,rules,terms,queries):
    # Pin every query scope into one clique, without adding constraints on it.
    seq,meta=order(members,list(terms)+list(map(scope,rules))+queries)
    assert meta[1]<=250000
    pos={v:i for i,v in enumerate(seq)}
    def owner(m):
        return min(bits(m),key=pos.get) if m else 0
    bags={p:p for p in seq+[0]}
    local=defaultdict(list)
    for m,c in terms.items():
        p=owner(m)
        bags[p]|=m
        local[p].append((m,m,c))
    for rule in rules:
        m=scope(rule)
        p=owner(m)
        bags[p]|=m
        local[p].append((m,sum(idx(-x) for x in rule if x<0),INF))
    for m in queries: bags[owner(m)]|=m
    children=defaultdict(list)
    parent={}
    for p in seq:
        sep=bags[p]^p
        q=owner(sep)
        bags[q]|=sep
        children[q].append(p)
        parent[p]=q
    w=Counter()
    msg={}
    def choose(z,y,k):
        best=msg.setdefault((z,y),{})
        if k[0]<INF:
            key=k[1]&bags[y]
            if key not in best or k<best[key]: best[key]=k
    def fill(p,back):
        nbr=children[p]+([parent[p]] if back and p else [])
        for x in sub(bags[p]):
            w['rows']+=1
            w['messages']+=len(nbr)+len(local[p])
            assert w['messages']<=12000000
            cost=sum(c for m,v,c in local[p] if x&m==v)
            if cost==INF: continue
            incoming=[]
            failures=0
            for q in nbr:
                item=msg.get((q,p),{}).get(x&bags[q])
                if item is None:
                    failures+=1
                    incoming.append(None)
                else:
                    cost+=item[0]
                    incoming.append(item[0])
            if not back:
                if not failures: choose(p,parent[p],(cost,x))
            else:
                if not failures: total[p][x]=cost
                for q,b in zip(children[p],incoming):
                    if failures==int(b is None):
                        choose(p,q,(cost-(b or 0),x))
    total=defaultdict(dict)
    for p in seq: fill(p,False)
    for p in [0]+seq[::-1]: fill(p,True)
    w['pointers']=sum(map(len,msg.values()))
    assert w['pointers']<=500000
    assert w['rows']==2*meta[1]+1 and total[0]
    def query(scope,mask,ones):
        p=owner(scope)
        return min(((v,p,x) for x,v in total[p].items() if x&mask==ones),default=(INF,None,None))
    def witness(record):
        cost,p,x=record
        assert total[p][x]==cost
        k=0
        todo=[(p,x,None)]
        while todo:
            z,y,last=todo.pop()
            k|=y
            for q in children[z]+([parent[z]] if z else []):
                if q==last: continue
                todo.append((q,msg[q,z][y&bags[q]][1],z))
        assert sum(v for m,v in terms.items() if k&m==m)==cost
        assert all(any(bool(k&idx(abs(x)))==(x>0) for x in rule) for rule in rules)
        return sum(members[u] for u in bits(k))
    return total[0][0],query,witness,meta,w

def observations(members,rules,terms,original):
    rep={x:v for v,s in members.items() for x in bits(s)}
    columns=[[(rep[idx(abs(x))],x<0) for x in r] for r in original]
    scopes=[sum(set(x for x,t in col)) for col in columns]
    low,query,decode,meta,w=calibrate(members,rules,terms,scopes)
    data=[]
    for scope0,col in zip(scopes,columns):
        parts={}
        for subset in sub((1<<len(col))-1):
            yes=no=0
            for j,(bit,on) in enumerate(col):
                if subset>>j&1:
                    if on: yes|=bit
                    else: no|=bit
            parts[subset]=query(scope0,yes|no,yes) if not yes&no else (INF,None,None)
        assert parts[0][0]==low and parts[(1<<len(col))-1][0]==INF
        data.append(parts)
    return low,data,decode,meta,w

def split_clause(c,owner):
    d=defaultdict(int)
    for i,x in enumerate(c): d[owner[idx(abs(x))]]|=1<<i
    return d

def onset(original,owner,low,data):
    return min(((max(cost[m][0] for m in split_clause(c,owner).values())-low,i)
                for i,(c,cost) in enumerate(zip(original,data))),default=(INF,None))

def partition(original,owner,low,data,radius):
    lab={p:p for p in set(owner.values())}
    def merge(u,v):
        a,b=sorted([lab[u],lab[v]])
        for x in lab:
            if lab[x]==b: lab[x]=a
    def required():
        for c,prices in zip(original,data):
            d=split_clause(c,{idx(abs(x)):lab[owner[idx(abs(x))]] for x in c})
            if any(prices[m][0]>low+radius for m in d.values()): continue
            pairs=[(u,v) for u,v in combinations(d,2) if prices[d[u]|d[v]][0]>low+radius]
            yield list(d),pairs
    while True:
        for paths,pairs in required():
            if len(pairs)>1: continue
            if pairs: merge(*pairs[0])
            else:
                for v in paths[1:]: merge(paths[0],v)
            break
        else: break
    rest=list(required())
    forced=Counter(lab.values())
    for paths,pairs in rest: merge(*pairs[0])
    assert not list(required())
    return (len(forced),max(forced.values(),default=0),len(rest),len(set(lab.values())),max(Counter(lab.values()).values(),default=0))
