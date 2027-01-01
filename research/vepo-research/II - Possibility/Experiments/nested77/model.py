from collections import Counter,defaultdict
from pathlib import Path
from itertools import combinations
import sys,hashlib,json,gzip,math
from functools import lru_cache
from products import bits,_volume
base=Path(__file__).resolve().parent.parent
def load(src):
    keys=json.loads((base/'contexts76/keys.json').read_bytes())
    seen={}
    for folder in ['native50','relative51','freeze53','native72']:
        for (n,p,x,h),y in zip(json.loads((base/folder/'keys.json').read_bytes()),json.loads((base/folder/'labels.json').read_bytes()),strict=True):
            if n=='021':assert seen.setdefault((p,x),(h,y))==(h,y)
    stats=Counter()
    files=defaultdict(list)
    ids={}
    demo=[]
    for line in gzip.open(Path(__file__).with_name('nodes.gz'),'rt'):
        tag,*nums=line.split()
        args=list(map(int,nums))
        if tag=='P':
            i,err=args
            if i>=len(keys):
                demo.append(line.strip())
                continue
            _,p,x,h=keys[i]
            raw=(src/str(i)).read_bytes()
            assert hashlib.sha256(raw).hexdigest()==h
            if (p,x) in seen:
                assert seen[p,x]==(h,err)
                stats['replay']+=1
            stats['flag']+=err
            fields={}
            files[p].append(fields)
            continue
        if i>=len(keys):
            demo.append(line.strip())
            continue
        if tag=='F':
            start,end,a,b,method=args
            assert 0<=start<=a<b<=end<=len(raw) and start not in fields
            body=raw[start:end]
            fields[start]=(raw[a:b],ids.setdefault(body,len(ids)),method,set())
            stats['method' if method else 'function']+=1
        else:
            assert tag=='C'
            owner,a,b,kind=args
            assert 0<=a<b<=len(raw)
            fields[owner][3].add((raw[a:b],kind))
            stats['calls']+=1
    assert demo==['P 282 0','F 0 59 3 7 0','C 0 14 15 2','C 0 32 35 1','F 39 57 42 46 0','C 39 51 52 0','P 283 1']
    print('inputs',len(ids),stats,flush=True)
    names=sorted(files)
    observations=defaultdict(int)
    providers=defaultdict(dict)
    for p,path in enumerate(names):
        values=files[path]
        for i,v in enumerate(values):
            for name,body,method,calls in v.values():
                providers[name].setdefault(p,[[] for _ in values])[i].append(body)
                for target,kind in calls:
                    observations[p,name,body,target,kind]|=1<<i
    for d in providers.values():
        for p,bags in d.items():d[p]=list(map(sorted,bags))
    return names,tuple((1<<len(files[p]))-1 for p in names),observations,providers
def constraints(data,mode):
    names,ds,obs,defs=data
    boxes=set()
    audit=Counter()
    bundles=defaultdict(lambda:defaultdict(int))
    examples=[]
    for (p,name,body,target,kind),active in obs.items():
        table=defs.get(target,{})
        if not table:
            audit['unsupported']+=1
            continue
        unique=len(table)==1 and all(len(b)<=1 for b in next(iter(table.values())))
        if mode=='U' and not unique:continue
        if mode=='D' and kind!=2 and not unique:continue
        audit['tracked']+=1
        for q,values in table.items():
            if q==p:continue
            audit['incidence']+=1
            assert audit['incidence']<2000000
            if ds[q]==1:continue
            diff=sum(1<<i for i,v in enumerate(values) if v!=values[0])
            if not diff:continue
            audit['varying']+=1
            if not active&1:
                boxes.add(tuple(sorted(((p,active),(q,diff)))))
                audit['pair']+=1
                if len(examples)<6:examples.append((names[p],name,target,names[q],kind))
            elif mode in ('J','B'):
                key=(p,name,body,active,target if mode=='J' else None)
                bundles[key][q]|=diff
    for (p,name,body,active,target),changes in bundles.items():
        for (q,x),(r,y) in combinations(changes.items(),2):
            guard=[] if active==ds[p] else [(p,active)]
            boxes.add(tuple(sorted(guard+[(q,x),(r,y)])))
            audit['higher']+=1
            assert audit['higher']<=1000000
    print('constraints',mode,audit,len(boxes),Counter(map(len,boxes)),examples,flush=True)
    return tuple(sorted(boxes))
def reduce(ds,boxes):
    var=[i for i,x in enumerate(ds) if x>1]
    return tuple(ds[i] for i in var),tuple(tuple((var.index(i),m) for i,m in b) for b in boxes)
def solve(ds,boxes,work):
    @lru_cache(None)
    def count(d):
        work['nodes']+=1
        assert work['nodes']<=150000
        if not all(d):return 0
        for b in boxes:
            work['scans']+=1
            assert work['scans']<=6000000
            if all(d[i]&s for i,s in b):
                v=list(d)
                n=0
                for i,s in b:
                    v[i]=d[i]&~s
                    if v[i]:n+=count(tuple(v))
                    v[i]=d[i]&s
                return n
        return math.prod(x.bit_count() for x in d)
    n=count(ds)
    (c,k,selected),=_volume(ds,boxes,[[0]*x.bit_length() for x in ds],work)
    assert n>=k and not any(all(selected[p]&s for p,s in b) for b in boxes)
    return n,k,selected
if __name__=='__main__':
    data=load(Path(sys.argv[1]))
    for mode in sys.argv[2:]:
        boxes=constraints(data,mode)
        ds,r=reduce(data[1],boxes)
        work=Counter()
        ans=solve(ds,r,work)
        print('result',mode,ans,work,flush=True)
        Path(sys.argv[1],mode+'.json').write_text(json.dumps([ds,r,ans]))
