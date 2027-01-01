from sample666 import *
def queue(V,G,w):
    rows=sorted(G)
    watch=defaultdict(list)
    count=[]
    q=deque()
    for j,r in enumerate(rows):
        count.append(len(r))
        if len(r)==1:q.append(r[0])
        for t in r:watch[-t].append(j)
    fixed={TRUE}
    while q:
        t=q.popleft()
        if t in fixed:continue
        assert -t not in fixed
        fixed.add(t)
        w.charge('notify',len(watch[t]))
        for j in watch[t]:
            count[j]-=1
            if count[j]==1:
                w.charge('unit',len(rows[j]))
                v,=[s for s in rows[j] if -s not in fixed]
                q.append(v)
    out=[]
    for r in rows:
        w.charge('scan',len(r))
        if fixed.isdisjoint(r):
            row=tuple(t for t in r if -t not in fixed)
            assert len(row)>1
            out.append(row)
    y={abs(t):t>0 for t in fixed if t!=TRUE}
    pending,R,H=eliminate(V-set(y),out,w,1000000)
    assert not pending and not R
    for i,pos,neg in reversed(H):
        y[i]=False
        for r in pos:
            w.charge("read",len(r))
            if not valid(y,[r]):y[i]=True;break
    assert valid(y,rows)
    return y

def checks():
    data=facts()
    rows=Path(__file__).with_name("sample.log").read_text().splitlines()
    for p,V,B,T,D in trials():
        doc=quotient(p,V,augmented(B,data[p]),T,D)
        costs=[]
        masks=set()
        for l in rows:
            if not l.startswith('sample '):continue
            key,j,integer,r,_=json.loads(l[7:])
            if tuple(key)!=p or not r[0]:continue
            x={i:bool(int(integer,16)>>i&1) for i in V}
            masks.add(integer)
            assert not valid(x,T)
            w=Work()
            z=queue(V,B|T|signed(D,labels(x,D)),w)
            assert labels(x,D)==labels(z,D)
            a=Work()
            y=restore(V,x,D,doc,True,a)
            assert valid(y,B|T) and a['read']==r[6]
            direct=sum(w[k] for k in ('notify','unit','scan','read'))
            costs.append([r[5],r[6],direct,r[7],w['order'],r[3],sum(z[i]!=x[i] for i in V)])
            print('queue',p,j,costs[-1],dict(w))
        print('aggregate',p,len(costs),len(masks),[sum(c) for c in zip(*costs)])
if __name__=='__main__':checks()
