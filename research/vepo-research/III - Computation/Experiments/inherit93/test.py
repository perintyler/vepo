from pathlib import Path
from bisect import bisect_left
from collections import Counter
import hashlib,random
base=(Path(__file__).parent.parent/'emit91/test.py').read_bytes()
assert hashlib.sha256(base).hexdigest()=='2172509637af9c61f45996942df394cb9e5c4bfdf968123e5e1e6f1114ed50d1'
exec(base.decode().split('\nstats=defaultdict')[0])
def split(n,w):
    if not n:return []
    if n<w:return [n]
    k,r=divmod(n,w)
    return [w]*(k-1)+[w+r]
def bare(n,w):
    return [(x,None) for x in split(n,w)]
def starts(seq):
    a=[0]
    for x,_ in seq:a.append(a[-1]+x)
    return a
def revise(seq,w,a,b,I,mode,m):
    A=starts(seq)
    n=A[-1]
    N=n+I-(b-a)
    left=[]
    right=[]
    m['enumerated']+=len(seq)
    for i,(l,hint) in enumerate(seq):
        L,H=A[i:i+2]
        if H<=a:
            safe=hint and H+hint[1]*w<=a
            left.append((l,hint if safe else None))
        elif b<=L:
            safe=hint and L-63>=b
            right.append((l,hint if safe else None))
        else:
            m['removed']+=1
            continue
        if hint and not safe:m['lost']+=1
    r=N-sum(x for x,_ in left+right)
    if mode=='grid':
        lookup={}
        for q,t in [(left,0),(right,N-sum(x for x,_ in right))]:
            for x,v in q:
                if v:lookup[t,x]=v
                t+=x
        out=[]
        t=0
        for x in split(N,w):
            out.append((x,lookup.get((t,x))))
            t+=x
        m['unaligned']+=len(lookup)-sum(bool(v) for x,v in out)
        return out
    if n<w:return bare(N,w)
    if 0<r<w and (left or right):
        x,v=left.pop() if left else right.pop(0)
        r+=x
        m['borrow']+=1
    out=left+bare(r,w)+right
    assert r<=I+6*w
    assert sum(x for x,v in out)==N and (N<w or all(w<=x<2*w for x,v in out))
    return out
def check(s,seq,w,L,H,p,m,mode):
    A=starts(seq)
    seen=set()
    def emit(a,b):
        i=max(a-63,0)
        j=min(b+63,len(s))
        seen.update(range(i,j))
        m['decode']+=j-i
        return b''.join(list(parts(s[i:j]))[a-i:b-i])
    def search():
        first=bisect_left(A,L)
        if A[first]>=H:return ok(emit(L,H),p)
        front=bytearray(emit(L,A[first]))
        need=len(front)+p
        i=first
        while len(front)<need:
            r=min(H,A[i+1])
            front.extend(emit(A[i],r))
            if r==H:return ok(front,p)
            i+=1
        if not ok(front,p):return False
        tail=[]
        j=bisect_left(A,H)
        c=0
        while c<2*w and j>first:
            j-=1
            x=emit(A[j],min(A[j+1],H))
            tail.append(x)
            c+=len(x)
        if not ok(b''.join(reversed(tail)),p):return False
        for k in reversed(range(first,j)):
            length,flag=seq[k]
            if flag is None:
                x=emit(A[k],A[k+1])
                a=A[k+1]
                t=a
                z=bytearray()
                while len(z)<2*w:
                    u=min(t+w,H)
                    assert t<u
                    z.extend(emit(t,u))
                    t=u
                good=x==(x+z[:p])[p:]
                bound=126*w+63 if mode=='wide' else t-a+63
                flag=good,(bound+w-1)//w
                assert flag[1]<=134
                m['learned']+=1
                m['neg']+=int(not good)
                seq[k]=length,flag
            else:
                m['hit']+=1
                m['false_hit']+=int(not flag[0])
            if not flag[0]:return False
        return True
    ans=search()
    m['raw']+=len(seen)
    m['queries']+=1
    return ans
tot=Counter()
def run(label,s,w,events,p):
    modes=['shift','wide','grid','cold']
    states={v:bare(len(s),w) for v in modes}
    cost={v:Counter() for v in modes}
    for j,event in enumerate([None]+events):
        if event:
            a,b,x=event
            assert 0<=a<=b<=len(s)
            s=s[:a]+x+s[b:]
            for v in modes:
                states[v]=bare(len(s),w) if v=='cold' else revise(states[v],w,a,b,len(x),v,cost[v])
        words=list(parts(s))
        full=b''.join(words)
        pos=[0]
        for u in words:pos.append(pos[-1]+len(u))
        assert full==encode(s,True)
        tot.update(parents=len(s),revisions=1)
        Q=[(0,len(s),p),(len(s)//5,len(s)*4//5,p),(0,min(len(s),3*w),1)]
        for v in modes:
            seq=states[v]
            m=cost[v]
            A=starts(seq)
            assert A[-1]==len(s)
            def audit(stage):
                for i,(z,flag) in enumerate(seq):
                    if not flag:continue
                    end=pos[A[i+1]]+2*w
                    assert end<=len(full)
                    raw=full[pos[A[i]]:end]
                    assert (periods(raw)<=w)==flag[0],(label,j,v,i,flag,raw)
                    m[stage]+=1
                    if stage=='inherited' and not flag[0]:m['transferred_negative']+=1
            audit('inherited')
            for l,r,d in Q:
                result=check(s,seq,w,l,r,d,m,v)
                assert result==ok(full[pos[l]:pos[r]],d),(label,j,v,l,r,d)
            audit('checked')
    for v,m in cost.items():
        print(label,v,dict(m))
        tot.update(queries=m['queries'])
w=32
run('front',b' '*8192,w,[(0,0,b' ')]*24,2)
run('center',b' '*8192,w,[(4096,4097,x) for x in [b'.',b' ']*6],1)
run('outlier',b' '*4050+b'.'+b' '*4100,w,[(0,0,b' ')]*10,1)
s=(b'q'+b'_'*62+b' ')*80
run('caps',s,w,[(1,1,b'_'),(1,2,b''),(64,64,b'qz '),(60,66,b' '),(0,1,b'Q'),(1,1,b'q'),(400,401,b' '),(0,0,b'qx ')]*2,3)
run('surgery',b' '*8192,w,[(0,0,b'  '),(5,8187,b''),(0,0,b' '*5500),(0,5511,b' '),(0,0,b' '*2000)],1)
run('seam',b'a'*95+b'b'+b'a'*1000,w,[(95,96,b'a'),(95,96,b'b'),(96,96,b' '),(94,98,b'aaa')],1)
print('total',dict(tot))
assert tot['queries']<=50000 and tot['parents']*4<=4000000
