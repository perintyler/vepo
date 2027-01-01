"""Certified packet admission, abstract exhaustive check and serial54 replay."""
import json,itertools,hashlib
from pathlib import Path
from collections import Counter
def eligible(queue,paid,K,B,P,stats):
    # slots (key, width, kind), kind '?' untouched, '+' success, '-' failed
    assert queue[0][-1]=='?' and 0<=paid<K
    slots=K-paid
    room=B+1-sum(kind!='?' for _,_,kind in queue)
    packet=[]
    for key,size,kind in queue:
        stats['scan']+=1
        if slots<=0 or kind=='-' or len(packet)>=min(P,room):break
        if kind=='?':packet.append(key)
        slots-=size
    assert packet
    return packet

def extremes(q,d,K):
    # No committed records. d may omit head or include known-unreachable roots.
    h=sum(x in '+-' for x in q)
    residual=0
    room=K
    for i,x in enumerate(q):
        if not room or x=='-':break
        if x=='+':
            room-=1
            continue
        n=min(int(x),room)
        residual+=n-(i in d)
        room-=n
    return h+len(d)+residual,h+len(d)-(0 in d)
def complete(q,d,K,values):
    paid=sum(x in '+-' for x in q)+len(d)
    n=0
    for i,x in enumerate(values):
        if n==K:break
        if x in ('+','-'):
            n+=1
            if x=='-':break
        elif x==0:
            n+=1
            paid+=i not in d
            break
        else:
            take=min(K-n,x)
            paid+=take-(i in d)
            n+=take
    return paid,paid-n
def abstract():
    cost=checks=0
    for length in range(1,4):
        for q in itertools.product('124+-',repeat=length):
            if q[0] in '+-':continue
            unknown=[i for i,c in enumerate(q) if c not in '+-']
            for bits in itertools.product((0,1),repeat=len(unknown)):
                d={i for i,b in zip(unknown,bits) if b}
                for K in range(1,7):
                    checks+=1
                    results=[]
                    for vals in itertools.product(*[(c,) if c in '+-' else range(int(c)+1) for c in q]):
                        assert cost<300000
                        cost+=1
                        results.append(complete(q,d,K,vals))
                    assert tuple(map(max,zip(*results)))==extremes(q,d,K),(q,d,K)
    print('abstract states/packets/caps',checks,'completions',cost)
def key(region,defaults):
    return ''.join(d if a=='*' else a for a,d in zip(region,defaults,strict=True))
def series(data,K,fail,P,B):
    global calls
    defaults=data['defaults']
    s=Counter()
    queue=[]
    delivered=[]
    buffer={}
    def request(region):
        global calls
        assert calls<200000
        calls+=1
        x=key(region,defaults)
        if x in fail:
            return [region,x,'failed',fail[x]],[]
        obs=data['observations'][x]
        cell=list(region)
        children=[]
        new=[]
        for i in obs['rank']:
            if cell[i]=='*':
                cell[i]=str(1-int(x[i]))
                child=''.join(cell)
                children.append((child,1<<child.count('*'),'?'))
                cell[i]=x[i]
                new.append(i)
        return [region,x,''.join(cell),new,obs['issue']],children[::-1]
    base,queue=request('*'*len(defaults))
    assert base==data['transcripts']['rank'][0]
    status=['complete']
    while queue:
        if len(delivered)==K:
            status=['limit',key(queue[0][0],defaults)]
            break
        region,_,kind=queue[0]
        if kind!='?':
            queue.pop(0)
            row=buffer.pop(region)
            delivered.append(row)
            if kind=='-':
                status=['failed',row[1],row[3]]
                break
            continue
        if B is None:
            packet=[]
            for r,_,k in queue:
                s['scan']+=1
                if k=='-' or len(packet)>=P:break
                if k=='?':packet.append(r)
        else:
            packet=eligible(queue,len(delivered),K,B,P,s)
        s['rounds']+=1
        s['attempts']+=len(packet)
        q=[]
        for r,width,k in queue:
            s['rebuild']+=1
            if r in packet:
                assert k=='?' and r not in buffer
                row,jobs=request(r)
                buffer[r]=row
                q.append((r,1,'-' if row[2]=='failed' else '+'))
                q.extend(jobs)
            else:q.append((r,width,k))
        queue=q
        s['peak']=max(s['peak'],len(buffer))
    s['waste']=s['attempts']-len(delivered)
    s['over']=int(s['attempts']>K)
    assert s['waste']==len(buffer)
    if B is not None:assert s['waste']<=B and not s['over']
    return delivered,status,s
def run(tag,data,stats):
    trace=data['transcripts']['rank'][1:]
    n=len(trace)
    modes=[(1,0),(4,1),(4,3),(4,None)]
    for K in range(n+1):
        for j in range(n+1):
            # j=n: all succeed. Some failures also have a second, distinguishable failure.
            fail={trace[j][1]:'first-'+str(j)} if j<n else {}
            if j+2<n and j%2:fail[trace[j+2][1]]='later'
            expected=trace[:min(K,j)]
            if j<K:
                expected=expected+[trace[j][:2]+['failed',fail[trace[j][1]]]]
                terminal=['failed',trace[j][1],fail[trace[j][1]]]
            elif K<n:terminal=['limit',trace[K][1]]
            else:terminal=['complete']
            for P,B in modes:
                rows,end,s=series(data,K,fail,P,B)
                assert rows==expected and end==terminal
                t=stats.setdefault((P,B),Counter())
                t['maxbuffer']= max(t['maxbuffer'],s.pop('peak',0))
                t['maxwaste']=max(t['maxwaste'],s['waste'])
                t.update(s)
                t['cases']+=1
                if K==n and j==n:print('full',tag,n,P,B,s['rounds'],s['scan'],s['rebuild'])
calls=0
abstract()
raw=(Path(__file__).parent.parent/'serial54/records.json').read_bytes()
print('input',hashlib.sha256(raw).hexdigest())
stats={}
for tag,data in json.loads(raw).items():run(tag,data,stats)
print('calls including bases',calls)
for m,s in stats.items():print('mode',m,dict(s))

