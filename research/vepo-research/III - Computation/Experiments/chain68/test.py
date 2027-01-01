from pathlib import Path
from itertools import product
import subprocess,sys,ast,random,collections
here=Path(__file__).parent
D,plain,new=sys.argv[1:4]
cost=collections.Counter()
def check():
    assert cost['direct']+cost['shadow']+cost["plain"]<=5100 and cost['shadow']<=500
    assert cost['messages']+cost['steps']+cost["p_steps"]+cost["p_logs"]<=4000000
def trace(a,b,x,S,force=0):
    s=a+x+b
    mask=b'0'*len(a)+b'1'*len(x)+b'0'*len(b)
    t=subprocess.run([S],input=f'{len(s)} 0 {force}\n'.encode()+s+mask,capture_output=True,check=True)
    h,label=t.stdout.decode().splitlines()[1].split('\t')
    flags,k,l,r,row,steps,ops,calls,tests,var,changed=map(int,h.split())
    cost.update(shadow=1,steps=steps,ops=ops,calls=calls,tests=tests,variable=var,shadow_bytes=len(s))
    check()
    assert k==x.count(10) and changed==int(bool(force))
    if S==new:
        ns=list(map(int,t.stderr.decode().split()))
        assert len(ns)==6 and ns[2]<=16*ns[0]
        cost.update(dict(zip(['sites','skip','extra','local_fail','join','heads'],ns)))
    return flags,k,l,r,row,label,None
def direct(a,b,xs):
    ss=[a+x+b for x in xs]
    t=subprocess.run([D],input=b''.join(str(len(s)).encode()+b'\n'+s for s in ss),capture_output=True,check=True)
    out=[]
    for s,line in zip(ss,t.stdout.decode().splitlines(),strict=True):
        starts,events,label=line.split('\t')
        cost.update(direct=1,direct_bytes=len(s),starts=len(starts.split()),messages=int(events))
        check()
        out.append(label)
    return out
def predict(anchor,w):
    flags,k,l,r,row,label,_=anchor
    assert l<=w<=r and not flags
    if row:
        line,tail=label.split(':',1)
        label=str(int(line)+w-k)+':'+tail
    return label
def rep(m,k):return b'\n'*k+b' '*(m-k)
rng=random.Random(65261219)
def sample(m):
    xs=[rep(m,k) for k in range(m+1)] if m<=80 else [rep(m,k) for k in (0,1,399,400,799,800)]
    for k in (1,2,m//3,m//2,m-2,m-1):
        for _ in range(2):xs.append(bytes(rng.sample(rep(m,k),m)))
    return list(dict.fromkeys(xs))

def runmode(mode,a,b,xs,truth):
    n=len(a)+len(xs[0])+len(b)
    data=f'{mode} {len(xs)} {n}\n'.encode()+b''.join(a+x+b for x in xs)
    t=subprocess.run([plain],input=data,capture_output=True,check=True)
    raw=t.stdout.decode().splitlines()[1:]
    rows=[]
    for x,y in zip(xs,raw,strict=True):
        h,label=y.split('\t')
        steps,msgs,reuse,span=map(int,h.split())
        cost.update(plain=1,p_steps=steps,p_logs=msgs,p_reuse=reuse,p_span=span)
        check()
        if truth[x]!=label:
            print('mismatch',i,mode,x,truth[x],label)
            assert mode
        rows.append([steps,msgs,reuse,span,int(label!=truth[x])])
    return rows
def totals(rows):
    return [sum(p) for p in zip(*rows)]
def near(xs):
    order=[xs[0]]
    left=xs[1:]
    while left:
        def footprint(x):
            a=order[-1]
            cost.update(pairs=1,bytes_examined=len(a))
            d=[i for i,(u,v) in enumerate(zip(a,x)) if u!=v]
            return d[-1]-d[0]+1
        x=min(left,key=footprint)
        order.append(x)
        left.remove(x)
    return order
def family(i,a,b,m,xs,low,agg):
    if low:xs=[rep(m,0),rep(m,m)]
    truth=dict(zip(xs,direct(a,b,xs),strict=True))
    assert len(truth)==len(xs)
    rows=[runmode(mode,a,b,xs,truth) for mode in range(3)]
    order=near(xs)
    indexed=dict(zip(order,runmode(2,a,b,order,truth)))
    rows.append([indexed[x] for x in xs])
    fresh,star,chain,greedy=map(totals,rows)
    request_min=sum(min(z[0] for z in t) for t in zip(*rows))
    by_weight={}
    for x,z in zip(xs,rows[0]):
        w=x.count(10)
        by_weight[w]=min(by_weight.get(w,10**9),z[0])
    before=cost.copy()
    pieces=[]
    for k in (sorted(by_weight) if low else range(m+1)):
        if pieces and k<=pieces[-1][3]:continue
        if len(pieces)>=64:break
        x=rep(m,k)
        if x not in truth:cost.update(extra_anchor=1)
        last=cost['steps']
        p=trace(a,b,x,new)
        if x in truth:
            assert p[5]==truth[x]
            assert cost['steps']-last==rows[0][xs.index(x)][0]
        if p[0]:
            print('refused',i,k,p[0])
            break
        pieces.append(p)
    diff=cost-before
    fall=fall_n=0
    for x,z in zip(xs,rows[0]):
        w=x.count(10)
        p=next((p for p in pieces if p[2]<=w<=p[3]),None)
        if p:assert predict(p,w)==truth[x]
        else:
            fall+=z[0]
            fall_n+=1
    charged=diff['steps']+fall
    baseline=min(star[0],chain[0],greedy[0])
    print(i,len(xs),fresh,star,chain,greedy,request_min,sum(by_weight.values()),charged,diff['shadow'],fall_n,fall,diff['ops'])
    agg.update(diff)
    agg.update(occ=len(xs),fresh=fresh[0],star=star[0],chain=chain[0],near=greedy[0],star_wrong=star[4],chain_wrong=chain[4],near_wrong=greedy[4],best_incremental=baseline,optimistic=request_min,weights=len(by_weight),oracle=sum(by_weight.values()),charged=charged,fall=fall,fall_n=fall_n,portfolio=min(charged,fresh[0]),losses=int(charged>baseline),wins=int(charged<baseline),ties=int(charged==baseline))

a,b=b'package\nc f(){t: ,/*',b'\n*/]:}'
xs=[bytes(t) for t in product(b' \n',repeat=4)]
cases=[('min',a,b,4,[xs[t^(t>>1)] for t in range(16)])]
for i,line in enumerate((here.parent/'reversal64/examples.txt').read_text().splitlines()[:12]):
    (a,b,m),_,_=ast.literal_eval(line)
    cases.append((i,a+b'/*',b'\n*/'+b,m,sample(m)))
cases.append(('wide',b'package p\n/*',b'\n*/\nvar x = )\n',800,sample(800)))
for low in (False,True):
    agg=collections.Counter()
    started=cost.copy()
    for i,a,b,m,xs in cases:family(i,a,b,m,xs,low,agg)
    print('selection',low,dict(agg))
    print('actual',low,dict(cost-started))
print('total',dict(cost))
