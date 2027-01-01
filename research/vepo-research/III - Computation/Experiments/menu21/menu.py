"""Balanced menu coverage. Exact educational implementation. Python integer
multiplication supplies exact products, no FFT complexity claimed for Python."""
from collections import Counter, defaultdict
from itertools import accumulate,product
from math import isqrt
import random,json
def conv(a,b,c):
    assert a and b
    width=(min(len(a),len(b)).bit_length()+7)//8
    def pack(seq):
        return int.from_bytes(b''.join(int(x).to_bytes(width,'little') for x in seq),'little')
    size=len(a)+len(b)-1
    c['products']+=1;c['product_bytes']+=width*(size+1)
    raw=(pack(a)*pack(b)).to_bytes(width*size,'little')
    return [int.from_bytes(raw[i:i+width],'little') for i in range(0,len(raw),width)]

def events(D,c):
    """Return first prefix length to achieve t, plus a parent for reconstruction.
    D rows are dicts from excess to representative choice index."""
    size=sum(1+max(d)+len(d) for d in D)
    lim=isqrt(size)+1
    batches=[];w=0
    for i,d in enumerate(D):
        u=1+max(d)+len(d)
        if not w or w+u>lim:
            batches.append([]);w=0
        batches[-1].append(i);w+=u
    width=1+sum(map(max,D))
    time=[len(D)+1]*width;time[0]=0
    parent=[None]*width
    for batch in batches:
        # In a small block, each local t records the earliest possible
        # terminal site. Keep its frozen source for exact traceback.
        local={0:None}
        for i in batch:
            old=list(local)
            for d in D[i]:
                c['local']+=len(old)
                for x in old:
                    local.setdefault(x+d,(i,x,d))
        bitmap=[int(i in local) for i in range(max(local)+1)]
        incoming=[int(v<=len(D)) for v in time]
        new=conv(bitmap,incoming,c)
        for t,val in enumerate(new[:width]):
            if not val or incoming[t]:continue
            if len(batch)==1:
                # A heavy single site needs its start time only. Store
                # a deferred lookup for at most one traceback per site.
                time[t]=batch[0]+1
                parent[t]=(batch[0],None)
            else:
                c['refine']+=len(local)
                i,k=min((local[k][0],k) for k in local if 0<k<=t and incoming[t-k])
                time[t]=i+1;parent[t]=(t-k,(local,k))
    def fill(t,answer):
        while t:
            dest,info=parent[t]
            if info is None:
                i=dest
                c['trace_checks']+=len(D[i])
                d=next(d for d in D[i] if t>=d and time[t-d]<=i)
                answer[i]=D[i][d];t-=d
            else:
                local,k=info
                while k:
                    i,k,d=local[k];answer[i]=D[i][d]
                t=dest
    return time,fill
def certify(menus,masks,mode):
    c=Counter()
    m=len(menus); L=len(masks)
    a=[min(map(len,row)) for row in menus]
    offset=list(accumulate(a,initial=0));B=L-offset[-1]
    D=[{len(w)-z:j for j,w in enumerate(row)} for z,row in zip(a,menus)]
    N=L+sum(1+sum(1+len(w) for w in row) for row in menus)
    if B<0 or B>sum(map(max,D)):return 'empty',None,c
    F,lf=events(D,c)
    if F[B]>m:return 'empty',None,c
    G,rf=events(D[::-1],c)
    def witness(i,j,t):
        c['tracebacks']+=1
        e=len(menus[i][j])-a[i]
        left=[d[0] for d in D]; right=left[::-1]
        lf(t,left); rf(B-e-t,right)
        z=left[:i]+[j]+right[::-1][i+1:]
        assert bad(menus,z,masks)
        return 'bad',z,c
    def possible(t,e,i):
        return 0<=t<=B-e and F[t]<=i and G[B-e-t]<m-i
    alphabet=sorted({ch for row in menus for w in row for ch in w})
    forbidden={ch:[int(ch not in mask) for mask in masks] for ch in alphabet}
    def snapshot(tab):
        c['snapshots']+=1
        return {ch:conv(tab[::-1],bits,c) for ch,bits in forbidden.items()}
    def test(tab,counts,i,j,changed):
        w=menus[i][j];e=len(w)-a[i]
        corrections=[(x,int(possible(x,e,i))-tab[x]) for x in sorted(changed) if 0<=x<=B]
        c['exceptions']+=len(corrections)
        for r,ch in enumerate(w):
            p=offset[i]+r
            if p>=L:continue
            c['queries']+=1;c['corrections']+=len(corrections)
            h=counts[ch][B+p]+sum(v*forbidden[ch][x+p] for x,v in corrections if x+p<L)
            assert h>=0
            if h:
                for x in range(B-e+1):
                    c['recover']+=1
                    if possible(x,e,i) and forbidden[ch][x+p]:return witness(i,j,x)
                assert False
    def per_word(i,j):
        w=menus[i][j];e=len(w)-a[i]
        if not w or e>B:return
        c['individual']+=1
        tab=[int(possible(x,e,i)) for x in range(B+1)]
        return test(tab,snapshot(tab),i,j,())
    if L==0:return 'covered',None,c
    if mode=='intervals':
        buckets=defaultdict(list)
        for i,row in enumerate(menus):
            for j,w in enumerate(row):
                if w:buckets[len(w)-a[i]].append((i,j))
        for e,pairs in buckets.items():
            if e>B:continue
            q=sum(len(menus[i][j]) for i,j in pairs)
            if len(pairs)**2<=q:
                for i,j in pairs:
                    found=per_word(i,j)
                    if found:return found
                continue
            updates=defaultdict(list)
            for x in range(B-e+1):
                l=F[x];r=m-G[B-e-x]
                if l<r:
                    updates[l].append((x,1));updates[r].append((x,0))
            cutoff=1+B//max(1,isqrt(q))
            tab=[0]*(B+1);changed=set();now=0;counts=None
            for i,j in pairs:
                while now<=i:
                    for x,v in updates[now]:
                        c['updates']+=1
                        changed.add(x)
                    now+=1
                if counts is None or len(changed)>=cutoff:
                    tab=[int(possible(x,e,i)) for x in range(B+1)]
                    counts=snapshot(tab);changed.clear()
                found=test(tab,counts,i,j,changed)
                if found:return found
    elif mode=='common':
        limit=isqrt(N)+1
        delta=[0]*m
        for t in F:
            if 1<=t<=m:delta[t-1]+=1
        for t in G:
            if 1<=t<=m:delta[m-t]+=1
        lo=0
        while lo<m:
            if delta[lo]>limit:
                c['heavy']+=1
                for j in range(len(menus[lo])):
                    found=per_word(lo,j)
                    if found:return found
                lo+=1;continue
            hi=lo;h=0
            while hi<m and h+delta[hi]<=limit:
                h+=delta[hi];hi+=1
            s=[int(g<=m-hi) for g in G]
            tab=[int(F[t]<=lo and s[B-t]) for t in range(B+1)]
            counts=snapshot(tab)
            pchange={t for t,k in enumerate(F) if lo<k<=hi}
            schange={t for t,k in enumerate(G) if m-hi<k<=m-lo}
            lce=make_lce([0]*len(s)+s+[0]*len(s),c)
            for i in range(lo,hi):
                for j,w in enumerate(menus[i]):
                    e=len(w)-a[i]
                    if not w or e>B:continue
                    changed=pchange|{B-e-y for y in schange}
                    y=0;diff=0
                    while y<len(s)+e:
                        y+=lce(len(s)+y,len(s)+y-e)
                        if y<len(s)+e:
                            changed.add(B-y);diff+=1;y+=1
                    assert diff<=2*h
                    c['differences']+=diff
                    found=test(tab,counts,i,j,changed)
                    if found:return found
            lo=hi
    else:raise ValueError(mode)
    return 'covered',None,c

def make_lce(bits,c):
    n=len(bits);rows=[bits];d=1
    while 2*d<=n:
        r=rows[-1];pairs=list(zip(r,r[d:]))
        names={p:i for i,p in enumerate(sorted(set(pairs)))}
        rows.append([names[p] for p in pairs]);d*=2
        c['ranks']+=len(pairs)
    def jump(i,j):
        length=0
        for k in reversed(range(len(rows))):
            c['lce_steps']+=1
            if max(i,j)<len(rows[k]) and rows[k][i]==rows[k][j]:
                i+=1<<k;j+=1<<k;length+=1<<k
        return length
    return jump
def bad(M,z,A):
    w=''.join(row[j] for row,j in zip(M,z,strict=True))
    return len(w)==len(A) and any(ch not in mask for ch,mask in zip(w,A))

def brute(M,A):
    status='empty';count=0
    for z in product(*(range(len(row)) for row in M)):
        if sum(len(row[j]) for row,j in zip(M,z))!=len(A):continue
        count+=1
        if bad(M,z,A):status='bad'
        elif status=='empty':status='covered'
    return status,count

def dp(M,A):
    L=len(A);cap=(1<<(L+1))-1
    masks={ch:sum((ch not in a)<<i for i,a in enumerate(A)) for ch in 'ab'}
    any_start=1;miss=0;letters=0;choices=0
    for row in M:
        an=mn=0
        for word in row:
            choices+=1; mismatch=0
            for j,ch in enumerate(word):
                mismatch|=masks[ch]>>j;letters+=1
            an|=any_start<<len(word)
            mn|=(miss | (any_start & mismatch))<<len(word)
        any_start=an & cap;miss=mn & cap
    return ('bad' if miss>>L else 'covered' if any_start>>L else 'empty',letters,choices,(L+64)//64)

def main():
    rng=random.Random(211219)
    cnt=Counter();work=[Counter(),Counter()]
    def verify(M,A,tag=None):
        reference=dp(M,A)
        if tag is None:
            status,n=brute(M,A)
            cnt[status]+=1;cnt['balanced']+=n
            assert status==reference[0]
        answers=[]
        for k,mode in enumerate(['intervals','common']):
            status,z,c=certify(M,A,mode)
            assert status==reference[0],(mode,M,A,status,reference)
            assert (z is not None)==(status=='bad') and (z is None or bad(M,z,A))
            answers.append(dict(c))
            if tag is None:work[k]+=c
        if tag:
            print(json.dumps([tag,len(M),len(A),reference,answers]))
    for row,L in [([['','aa'],['','bb']],1),([['','aaa','bbb'],['','bb']],3),([['','a','a','aaa'],['','bb']],3),([['','']],0),([],0),([['a','b'],['','bb']],2)]:
        for sym in ('ab','a','b',''):verify(row,[sym]*L)
    for i in range(900):
        M=[[''.join(rng.choices('ab',k=rng.randrange(5))) for _ in range(rng.randrange(1,4))] for _ in range(rng.randrange(1,7))]
        L=rng.randrange(15) if i%2 else sum(len(rng.choice(row)) for row in M)
        A=rng.choices(['a','b','ab',''],k=L) if i%4 else ['ab']*L
        verify(M,A)
    print(json.dumps(['tiny',cnt,work]))
    for m in (32,256,1024):
        verify([['','ab']]*m,['ab']*m,'balanced')
        verify([['','ab']]*m,['ab']*(m-1)+['a'],'tail')
    verify([['ab']]*256,['ab']*512,'singleton')
    verify([['','a'*i] for i in range(1,36)]+[['','a'*500,'b'*501]],['ab']*600,'large')
    verify([['','a'*i,'b'*(i+1)] for i in range(1,45)],['ab']*530,'varied')
    verify([['','ab']]*96+[['a'*j for j in range(90)]]+[['','aab']]*96,['ab']*288,'wide')
if __name__=='__main__':main()

