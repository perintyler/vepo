from sample666 import *
def samples():
    data=defaultdict(list)
    for line in (Path(__file__).parent.parent/'exactlift666/sample.log').read_text().splitlines():
        if not line.startswith("sample "):continue
        p,j,h,r,stats=json.loads(line[7:])
        if r[0]:data[tuple(p)].append((j,int(h,16),r))
    for p,V,B,T,D in trials():
        for j,h,r in data[p]:
            x={i:bool(h>>i&1) for i in V}
            assert valid(x,B) and not valid(x,T)
            yield p,j,V,B,T,D,x,r

def flips(B,T,D,x):
    rows=set()
    for r in B|T|signed(D,labels(x,D)):
        if TRUE in r or any(-t in r for t in r):continue
        row=frozenset(-t if x[abs(t)] else t for t in r if t!=-TRUE)
        assert row
        rows.add(row)
    return frozenset(rows)
def reach(rows,w):
    unmet={}
    queue=deque()
    watch=defaultdict(list)
    for r in rows:
        w.charge('index',len(r))
        prerequisites=[-i for i in r if i<0]
        for i in prerequisites:watch[i].append(r)
        unmet[r]=len(prerequisites)
        if not prerequisites:queue.append(r)
    live=set()
    active=set()
    while queue:
        r=queue.popleft()
        active.add(r)
        w.charge('forward',len(r))
        for i in r:
            if i<0 or i in live:continue
            live.add(i)
            w.charge('forward',len(watch[i]))
            for e in watch[i]:
                unmet[e]-=1
                if not unmet[e]:queue.append(e)
    return live,frozenset(active)

def propagate(rows,pins,w):
    fixed=set()
    while pins:
        s=set(pins)
        if any(-i in s or -i in fixed for i in s):return None
        fixed|=s
        new=set()
        opposite={-i for i in s}
        for r in rows:
            w.charge('scan',len(r))
            if not r.isdisjoint(s):continue
            e=r-opposite
            if not e:return None
            new.add(e)
        rows=frozenset(new)
        pins={i for e in rows if len(e)==1 for i in e}
    return frozenset(i for i in fixed if i>0),rows

def split(rows,w):
    idx=defaultdict(list)
    for r in rows:
        w.charge("component",len(r))
        for i in r:idx[abs(i)].append(r)
    seen=set()
    for i in sorted(idx):
        if i in seen:continue
        cluster=set()
        vertices=set()
        q=[i]
        while q:
            v=q.pop()
            if v in seen:continue
            seen.add(v)
            vertices.add(v)
            for r in idx[v]:
                if r not in cluster:
                    cluster.add(r)
                    q.extend(map(abs,r))
        yield vertices,frozenset(cluster)

def profile(p,j,V,B,T,D,x,r):
    rows=flips(B,T,D,x)
    w=Work()
    live,subset=reach(rows,w)
    state=propagate(subset,{t for z in subset if len(z)==1 for t in z},w)
    forced,rem=state
    active,res=reach(rem,w)
    sizes=sorted([len(g) for g,e in split(res,w)],reverse=True)
    loose=sum(1 for e in rows if min(e)>0)
    lower=[]
    used=set()
    for e in sorted((e for e in res if min(e)>0),key=lambda e:(len(e),sorted(e))):
        if e.isdisjoint(used):
            used.update(e)
            lower.append(e)
    print('scope',p,j,len(V),loose,len(live),len(active),len(forced),len(lower)+len(forced),r[3],len(sizes),sizes[:5],dict(w))

if __name__=='__main__':
    for args in samples():profile(*args)
