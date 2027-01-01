import gzip,json,random,sys
from pathlib import Path
from collections import Counter,defaultdict
print(sys.version)
X=Path(__file__).parent
with gzip.open(X.parent/'split206'/'raw1.json.gz') as f:d=json.load(f)
docs=[s.encode()+b'\0' for s in d['samples']]
def tape(i):
    for w in d['forced'][i].split('\t')[0].split():
        if w[0].isdigit():
            q,p,t,m,r,z,y,e=map(int,w.split(','))
            yield q,p,(t-p,m-p if m>=0 else -1,r-p,z,y,e)
def norm(q,v):
    a,b,c,z,y,e=v
    return a,b,c,86 if q<165 and 86<=z<=89 else z,y,e
def word(i):
    return tuple((q,p,norm(q,v)) for q,p,v in tape(i))
states=probes=lookups=0
def oracle(G):
    masks=defaultdict(int)
    for i in G:
        masks['class',word(i)]|=1<<i
        for q,p,v in tape(i):masks[q,docs[i][p:p+v[2]+1]]|=1<<i
    edges=sorted(set(masks.values()),key=int.bit_count)
    minimal=[]
    for e in edges:
        if not any(t&e==t for t in minimal):minimal.append(e)
    def cover(E,best):
        global states
        states+=1
        assert states<=1000000
        if not E:return []
        if best<=0:return None
        # greedy packing lower
        n=0;s=0
        for e in E:
            if not e&s:
                n+=1;s|=e
        if n>best:return None
        result=None
        a=E[0]
        while a:
            bit=a&-a
            a^=bit
            z=cover([e for e in E if not e&bit],best-1)
            if z is not None:
                result=[bit.bit_length()-1]+z
                best=len(z)
                if n==len(result):break
        return result
    optimum=cover(minimal,len(G))
    assert all(e&sum(1<<i for i in optimum) for e in edges)
    print('offline',len(G),len({word(i) for i in G}),len(masks),len(minimal),optimum)
    return optimum
def play(G,mode,seed=212):
    global probes
    rng=random.Random(seed)
    known={};chosen=[]
    C=Counter()
    reps={}
    left=G.copy()
    result={}
    def check(j,W):
        global lookups
        for q,p,u in W:
            lookups+=1
            assert lookups<=5000000
            C['calls']+=1
            a=known.get(q)
            while a is not None and None not in a:
                C['bytes']+=1
                a=a.get(docs[j][p])
                p+=1
            if a is None or norm(q,a[None])!=u:return False
        return True
    def dist(i,j):
        C['distance']+=len(docs[i])
        return sum(a!=b for a,b in zip(docs[i],docs[j],strict=True))
    while left:
        if isinstance(mode,list):i=next(j for j in mode if j in left)
        elif mode=='random':i=rng.choice(left)
        elif mode=='far' and chosen:i=max(left,key=lambda j:min(dist(j,k) for k in chosen))
        else:i=left[0]
        probes+=1
        assert probes<=500000
        chosen.append(i)
        reps.setdefault(word(i),i)
        for q,p,v in tape(i):
            a=known.setdefault(q,{})
            for c in docs[i][p:p+v[2]+1]:
                assert None not in a
                a=a.setdefault(c,{})
                C['put']+=1
            if not a:a[None]=v
            assert a=={None:v}
        for j in left:
            for W,k in reps.items():
                if check(j,W):
                    result[j]=k
                    break
        assert i in result
        left=[j for j in left if j not in result]
    assert all(word(j)==word(k) and d['forced'][j].split('\t')[-1]==d['forced'][k].split('\t')[-1] for j,k in result.items())
    return chosen,C
for G in [list(range(64))]+[[i for i in range(64,128) if len(docs[i])==n+1] for n in (67,105,98,62)]:
    opt=oracle(G)
    for m in [opt,'first','far','random']:
        r,c=play(G,m)
        print(m,r,c)
        assert len(r)>=len(opt)
    print('sample',Counter(len(play(G,'random',seed)[0]) for seed in range(32)))
print(states,probes,lookups)
