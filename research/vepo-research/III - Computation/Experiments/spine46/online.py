import sys
from random import Random
from itertools import product
left=450000
def pay(n):
    global left
    if n>left:raise RuntimeError('reservation')
    left-=n
lf,sp,x,star='\n x*'
def cls(c):
    return lf if c==lf else star if c==star else sp

def observe(menus,vec,commands,fail,leak=False):
    s=''.join(m[i] for m,i in zip(menus,vec))
    n=len(s)
    pay(2*n+len(menus)+1)
    label=[]
    for j,pair in enumerate(menus):
        assert len(pair[0])==len(pair[1])
        label.extend([j]*len(pair[0]))
    t=''.join(m[1-i] for m,i in zip(menus,vec))
    asked={}
    def ask(j):
        asked.setdefault(j,vec[j])
    for j,(a,b) in enumerate(menus):
        if a.count(lf)!=b.count(lf):ask(j)
    def cut(p):
        pay(1)
        if 0<p<n and label[p-1]==label[p]:
            j=label[p]
            start=label.index(j)
            if s[start:p].count(lf)!=t[start:p].count(lf):ask(j)
        i=s.rfind(lf,0,p)
        if i>=0:
            j=label[i]
            start=label.index(j)
            end=min(p,start+len(menus[j][0]))
            if t.rfind(lf,start,end)!=i:ask(j)
        return s.count(lf,0,p),p-1-i
    cut(n)
    blocked=set()
    plain=set()
    unknown=set(range(n))
    events=[]
    h=0
    pay(len(commands))
    for a,b,pref in commands:
        p=(a,b)[h%2]
        unknown.discard(p)
        mobile=pref and s[p]!=star
        if mobile:
            plain.add(p)
            if t[p]==star or (cls(s[p])!=cls(t[p]) and {s[p],t[p]}!={lf,sp}):
                ask(label[p])
            obs=int(leak and s[p]==lf)
        else:
            if cls(s[p])!=cls(t[p]):ask(label[p])
            blocked.add(p)
            r,c=cut(p)
            cut(p+1)
            obs=3+ord(cls(s[p]))+r*3+c
        events.append((p,mobile,obs))
        h=h*3+obs
    for p in sorted(unknown):
        cut(p)
        cut(p+1)
    fallback=fail and h%3==1
    if fallback:
        for j,m in enumerate(menus):
            if m[0]!=m[1]:ask(j)
    sites=plain-blocked
    reset=False
    movable=set()
    for p in reversed(range(n)):
        if p not in sites:reset=False
        elif reset:movable.add(p)
        elif s[p]==lf:reset=True
    fixed=set()
    delta=0
    for p,j in enumerate(label):
        u,v=s[p],t[p]
        if p in movable and {u,v}=={lf,sp}:
            delta+=(v==lf)-(u==lf)
        elif p not in unknown and cls(u)!=cls(v):fixed.add(j)
        elif p in unknown and (u==lf)!=(v==lf):fixed.add(j)
        if fallback and u!=v:fixed.add(j)
        if p+1==n or p+1 not in movable or label[p+1]!=j:
            if delta:fixed.add(j)
            delta=0
    assert fixed==set(asked),(s,t,vec,fixed,asked,events)
    return tuple(asked),tuple(v if i in fixed else None for i,v in enumerate(vec)),tuple(events),fallback
def series(menus,commands,fail=False,leak=False):
    d=len(menus)
    pay(1)
    values={}
    branches={}
    for v in product(range(2),repeat=d):
        order,cell,events,bad=observe(menus,v,commands,fail,leak)
        values[v]=(order,cell,bad)
        prefix=()
        for j in order:
            assert branches.setdefault(prefix,j)==j,('query',v,prefix,j)
            prefix+=((j,v[j]),)
        assert branches.setdefault(prefix,(cell,events,bad))==(cell,events,bad),('leaf',v)
    distinct=len({c for _,c,_ in values.values()})
    def schedule(mode,path):
        pay(1)
        v=tuple(path.get(i,0) for i in range(d))
        order,c,_=values[v]
        if mode!='online':order=sorted(order,reverse=mode=='reverse')
        total=1
        for i in order:
            if i in path:continue
            total+=schedule(mode,{**path,i:1})
            path[i]=0
        return total
    counts=[schedule(mode,{}) for mode in ('online','address','reverse')]
    assert counts[0]==distinct
    return len(values),distinct,*counts,sum(b for _,_,b in values.values())

print(sys.version)
rng=Random(461219)
random=[]
for i in range(40):
    d=i%5+1
    menus=[]
    for j in range(d):
        width=rng.randint(1,4)
        a=''.join(rng.choices('\n x*',k=width))
        b=''.join(rng.sample(a,width)) if rng.randrange(2) else ''.join(rng.choices('\n x*',k=width))
        menus.append((a,b))
    n=sum(len(a) for a,b in menus)
    commands=[(rng.randrange(n),rng.randrange(n),rng.randrange(4)>0) for _ in range(rng.randrange(2*n+3))]
    random.append(series(menus,commands,i%3==0))
print('random 40',list(map(sum,zip(*random))),450000-left)

swap=('\n ',' \n')
tail=(' ','\n')
sep=('*','*')
for m in range(1,5):
    menus=[swap,tail,sep]*m
    commands=[(p,p,True) for p in range(4*m)]
    if 2**len(menus)*100>left:
        print('skip wide with duplicate axes',m)
        break
    row=series(menus,commands)
    print('tail',m,row)
    assert row[1:5]==(3**m,3**m,4**m,3**m)
for commands in [[(0,0,1),(1,1,1)],[(0,0,1),(1,1,1),(2,2,1)],[(0,0,1),(1,1,1),(2,2,1),(2,2,0)]]:
    print('revisit',len(commands),series([swap,(lf,lf)],commands))
try:series([swap,(lf,lf)],[(0,0,1),(1,1,1),(2,2,1)],leak=True)
except AssertionError as ex:
    assert ex.args[0][0]=='leaf'
    print('caught hidden leak',ex)
else:raise AssertionError
print('charges',450000-left)

