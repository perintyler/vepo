from random import Random
from itertools import permutations,combinations
from collections import Counter
import sys
left=450000
def pay(n):
    global left
    assert left>=n
    left-=n

A='\n x*'
L='\n'
INF=10**9

def stream(s,visits):
    yield (len(s),None)
    seen=set()
    for p,mode in visits:
        seen.add(p)
        a=s[p]
        if mode=='start':
            yield (p,None)
            yield (p+1,None)
            continue
        plain=mode=='try' and a!='*'
        accept={a}
        if mode!='raw' and a in ' x':accept.update(' x')
        if plain and a in ' \n':accept.update(' \n')
        yield(p,set(A)-accept)
        if not plain:
            yield(p,None)
            yield(p+1,None)
    for p in range(len(s)):
        if p not in seen:
            yield(p,None)
            yield(p+1,None)

def build(s,tape):
    n=len(s)
    # Shared compression: one per allowed-set initialization, cut flag, event and emission
    base=2*n+1+len(tape)
    pay(base)
    remain=[set(A) for _ in s]
    used=set()
    clean=[]
    for p,ban in tape:
        if ban==None:
            if p in used:continue
            used.add(p)
        else:
            if not remain[p]&ban:continue
            remain[p]-=ban
        pay(1)
        clean.append((p,ban))
    base+=len(clean)
    # Extra index cost
    extra=4*n+n+1+len(clean)+n+1
    pay(extra)
    ranks=[dict.fromkeys(A,INF) for _ in s]
    point=[INF]*(n+1)
    for j,(p,ban) in enumerate(clean,1):
        if ban==None:point[p]=2*j
        else:
            for byte in ban:
                pay(1)
                extra+=1
                ranks[p][byte]=min(2*j,ranks[p][byte])
    suffix=point.copy()
    for p in reversed(range(n)):
        if s[p]!=L:suffix[p]=min(point[p],suffix[p+1])
    return base,extra,clean,(ranks,point,suffix)

def indexed(s,menus,tables):
    ranks,point,suffix=tables
    keys=[]
    steps=0
    for j,(l,alt) in enumerate(menus):
        pay(1+len(alt))
        steps+=1+len(alt)
        r=l+len(alt)
        best=INF
        count=0
        changed=False
        for p,z in enumerate(alt,l):
            a=s[p]
            count+=(a==L)-(z==L)
            if a==L or z==L:changed=a!=z
            best=min(best,ranks[p][z])
            if count:best=min(best,point[p+1])
            elif changed:best=min(best,point[p+1]+1)
        if count:best=0
        elif changed:best=min(best,suffix[r]+1)
        if best<INF:keys.append((best,j))
    class Key:
        comparisons=0
        def __init__(self,a):self.pair=a
        def __lt__(self,other):
            pay(1)
            Key.comparisons+=1
            return self.pair<other.pair
    ordered=sorted(keys,key=Key)
    assert len({t for t,j in keys if t})==sum(t!=0 for t,j in keys)
    return tuple(j for _,j in ordered),steps,Key.comparisons


def replay(s,menus,tape):
    steps=len(s)+len(tape)+len(menus)+sum(len(v) for l,v in menus)
    pay(steps)
    owner={}
    counts=set()
    last={}
    wanted={}
    for j,(l,alt) in enumerate(menus):
        c=0
        a=b=-1
        for p,z in enumerate(alt,l):
            assert p not in owner
            owner[p]=(j,z)
            if s[p]==L:a=p
            if z==L:b=p
            c+=(s[p]==L)-(z==L)
            if c:counts.add(p+1)
            last[p]=(a,b)
        if c:wanted[j]=True
    prev=[-1]
    for i,a in enumerate(s):
        prev.append(i if a==L else prev[-1])
    for p,ban in tape:
        if ban!=None:
            if p in owner and owner[p][1] in ban:wanted[owner[p][0]]=True
        else:
            if p in counts:wanted[owner[p-1][0]]=True
            if prev[p] in owner:
                j=owner[prev[p]][0]
                l,v=menus[j]
                x,y=last[min(p,l+len(v))-1]
                if x!=y:wanted[j]=True
    return tuple(wanted),steps

def suite(tag,s,visits,batches):
    pay(len(visits)+len(s))
    tape=list(stream(s,visits))
    base,extra,clean,tables=build(s,tape)
    totals=[0]*5
    for menus in batches:
        a,n=replay(s,menus,tape)
        b,m=replay(s,menus,clean)
        c,k,t=indexed(s,menus,tables)
        assert a==b==c,(tag,menus,a,b,c)
        totals=[x+y for x,y in zip(totals,[n,m,k,t,len(c)])]
    n,m,k,t,out=totals
    print(tag,len(s),len(tape),len(clean),len(batches),'build',base,extra,'replay',n,m,'lookup',k,t,'keys',out,'with prep',n,base+m,base+extra+k+t)
    return c

print(sys.version)
rng=Random(481219)
s='x \n'+'x'*21+'  \n\n'
before=[(1,'try'),(2,'try'),(24,'try'),(25,'try'),(26,'try')]
queries=[(1,'\n '),(24,'\n  ')]
assert suite('two demands',s,[(25,'start')]+before,[queries])==(1,0)
assert suite('past reset',s,[(24,'start')]+before,[[queries[0]]])==(0,)

for d in [7,31,128]:
    s=''.join(rng.choices(A,k=d))
    visits=[(rng.randrange(d),rng.choice(['try','start','block','raw'])) for _ in range(d*3)]
    def batch():
        at=rng.randint(0,1)
        menus=[]
        while at<d:
            w=rng.randint(1,min(d-at,7))
            v=s[at:at+w]
            b=rng.choice([v,''.join(rng.sample(v,w)),''.join(rng.choices(A,k=w))])
            menus.append((at,b))
            at+=w+rng.randrange(3)
        return menus
    suite('one',s,visits,[batch()])
    suite('many',s,visits,[batch() for _ in range(18)])
    suite('tiny',s,visits,[[(rng.randrange(d),'x')] for _ in range(22)])
    suite('full',s,visits,[[(i,'*') for i in range(d)] for _ in range(5)])
s=' x\n'*32
visits=[(i,'try') for i in range(len(s))]*12
suite('revisited',s,visits,[[(i*3,'\nx ') for i in range(32)]]*24)
suite('short',s,[],[[(0,' ')],[],[(0,'')]])
# Any ordered first-match list can be recovered using only two-site queries.
for d in range(1,6):
    orders=set()
    s='x'*d
    for p in permutations(range(d)):
        tape=list(stream(s,[(i,'raw') for i in p]))
        base,extra,clean,table=build(s,tape)
        sig=[]
        for i,j in combinations(range(d),2):
            order,_,_=indexed(s,[(i,' '),(j,' ')],table)
            assert order[0]==int(p.index(i)>p.index(j))
            sig.append(order[0])
        assert tuple(sig) not in orders
        orders.add(tuple(sig))
    print('signatures',d,len(orders))
print('charged',450000-left)

