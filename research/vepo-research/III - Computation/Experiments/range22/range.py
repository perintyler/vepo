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
    elif mode in ['common','two','right','left','forward']:
        limit=isqrt(N)+1
        widths=list(map(width,D))
        sums=list(accumulate(widths,initial=0))
        if any(not w and len(d)>4 for d,w in zip(D,widths)):
            raise ValueError("unsupported irregular menu")
        def heavy(i):
            # F,G contain full supports even if a run crosses the query range.
            by=defaultdict(list)
            for j,w in enumerate(menus[i]):
                if w:by[len(w)-a[i]].append(j)
            if not by:return
            before,after=sums[i],sums[-1]-sums[i+1]
            reverse=(mode=='two' and before>after) or mode=='left'
            fallback=(mode=='right' and after<limit) or (mode=='two' and 2*widths[i]>sums[-1])
            if mode in ['right','two'] and (fallback or not widths[i]):
                c['separate']+=1
                for e,js in by.items():
                    if e>B:continue
                    tab=[int(possible(x,e,i)) for x in range(B+1)]
                    counts=snapshot(tab)
                    for j in js:
                        found=test(tab,counts,i,j,())
                        if found:return found
                return
            stable,move=(G,F) if reverse else (F,G)
            stable_size,move_size=(m-i-1,i) if reverse else (i,m-i-1)
            def active(x,e):
                return 0<=x<=B-e and stable[x]<=stable_size and move[B-e-x]<=move_size
            runs=[]
            for y,g in enumerate(move):
                if g<=move_size:
                    if runs and runs[-1][1]==y:runs[-1][1]+=1
                    else:runs.append([y,y+1])
            minwidth=before if reverse else after
            assert all(hi-lo>=minwidth+1 for lo,hi in runs)
            c['backward' if reverse else 'forward']+=1
            c['runs']+=len(runs)
            changed=set();init=False
            # For a reverse query the target coordinate is p-x, so the
            # coefficient at p of the non-reversed product is needed.
            top=min(max(by),B)
            for e in range(top,-1,-1):
                if e!=top:
                    for lo,hi in runs:
                        for x in [B-e-hi, B-e-lo]:
                            c['endpoint']+=1
                            if 0<=x<=B and stable[x]<=stable_size:
                                assert active(x,e)!=active(x,e+1)
                                changed.add(x)
                if e not in by:continue
                if e==top or not init or len(changed)>=limit:
                    init=True
                    tab=[int(active(x,e)) for x in range(B+1)]
                    if reverse:
                        counts={ch:conv(tab,flags,c) for ch,flags in forbidden.items()}
                        c['snapshots']+=1
                    else:counts=snapshot(tab)
                    changed.clear()
                corr=[(x,int(active(x,e))-tab[x]) for x in sorted(changed)]
                for j in by[e]:
                    for r,ch in enumerate(menus[i][j]):
                        p=offset[i]+r+(B-e if reverse else 0)
                        c['menu_queries']+=1;c['menu_corrections']+=len(corr)
                        # A baseline count may include placements that became
                        # out of bounds. The off-domain mask is zero.
                        h=counts[ch][p if reverse else B+p]
                        for x,v in corr:
                            t=p-x if reverse else p+x
                            if 0<=t<L:h+=v*forbidden[ch][t]
                        assert h>=0
                        if h:
                            for x in range(B-e+1):
                                c['recover']+=1
                                if active(x,e) and forbidden[ch][p-x if reverse else p+x]:
                                    return witness(i,j,B-e-x if reverse else x)
                            assert False
        delta=[0]*m
        for t in F:
            if 1<=t<=m:delta[t-1]+=1
        for t in G:
            if 1<=t<=m:delta[m-t]+=1
        lo=0
        while lo<m:
            if mode in ['left','forward'] or delta[lo]>limit:
                c['heavy']+=1
                if mode!='common':
                    found=heavy(lo)
                    if found:return found
                    lo+=1;continue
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

def width(d):
    """Minimum width of an excess run, requiring width >= a quarter of the hull."""
    first=prev=0
    k=max(d)
    for e in sorted(d):
        if e>prev+1:
            k=min(k,prev-first);first=e
        prev=e
    k=min(k,prev-first)
    return k if k*4>=prev else 0

def trial():
    rng=random.Random(221219)
    counts=Counter();metrics=defaultdict(Counter)
    def check(M,A,label=None):
        ref=dp(M,A)
        if not label:
            status,num=brute(M,A)
            counts['balanced']+=num
            counts[status]+=1
            assert ref[0]==status
        rows={}
        for mode in (['two','right','left','forward'] if not label else ['two','right','common']):
            status,z,c=certify(M,A,mode)
            assert status==ref[0],(M,A,mode,ref,status)
            assert (z is not None)==(status=='bad') and (z is None or bad(M,z,A))
            if not label:metrics[mode]+=c
            else:rows[mode]=dict(c)
        if label:print(json.dumps([label,len(A),ref,rows]))
    for i in range(700):
        M=[]
        for _ in range(rng.randrange(1,6)):
            k=rng.randrange(1,5)
            options=rng.choice([list(range(k)),[0,1,3,4],[0,0,2],[0,3]])
            start=rng.randrange(3)
            M.append([''.join(rng.choices('ab',k=start+j)) for j in options])
        L=rng.randrange(20) if i%2 else sum(len(rng.choice(row)) for row in M)
        A=['ab']*L
        for _ in range(rng.randrange(4)):
            if L:A[rng.randrange(L)]=rng.choice(['a','b',''])
        check(M,A)
    print(json.dumps(['tiny',counts,metrics]))
    for q in [4,8,12]:
        M=4*q*q;B=(1<<(q*M+q*q).bit_length())-1
        prefix=[['','a'*(1<<r)] for r in range(B.bit_length())]
        center=[['a'*i for i in range(q+1)]]*q
        suffix=[['','a'*M]]*q
        check(prefix+center+suffix,['a']*B,'audit'+str(q))
        check(suffix+center+prefix,['a']*B,'mirror'+str(q))
    check([['','a'*2]]*100+[['a'*i for i in range(101)]]+[['','a'*4]]*100,['a']*350,'dominant')
    check([['a'*i for i in [0,1,2,5,6,7]]]*32+[['','a'*256]]*8,['a']*1100,'holes')
    check([['','a'*256]]*10+[['a'*i for i in range(13)]]*24+[['','a'*256]]*10,['a']*2200,'two-sided')
    try:
        certify([['','a','aa','aaa','a'*8]],['a']*8,'two')
    except ValueError as e:assert str(e)=='unsupported irregular menu'
    else:assert False
    print('unsupported witness retained')
if __name__=='__main__':trial()

