from pathlib import Path
import sys
base=Path(__file__).resolve().parent.parent
sys.path.append(str(base/'reach79'))
from dynamic import *
def split(m,cs):
    ans=[m]
    for c in cs:
        ans=[z for x in ans for z in [x&c,x&~c] if z]
    return tuple(sorted(ans))
def dominates(m,n):return all(any(x&y==x for y in n) for x in m)
def scopes(data,fan):
    files,ds,_,_=data
    names,rows=extract(data,fan)
    w=Counter()
    var=[i for i,x in enumerate(ds) if x>1]
    edges={}
    change=defaultdict(dict)
    for n,parts in rows.items():
        edges[n]=0
        for p,v in parts.items():
            bags=defaultdict(int)
            for i,(h,s) in enumerate(v):
                edges[n]|=s
                bags[h]|=1<<i
            if len(bags)>1:change[n][p]=tuple(bags.values())
    possible=closure(edges,w)
    varying=sum(change)
    @lru_cache(None)
    def profile(u):
        cols=defaultdict(list)
        for n in bits(u):
            for p,s in change[n].items():cols[p].extend(s)
        return tuple(split(ds[p],cols[p]) for p in var)
    answer=json.loads((base/'reach79/answers.json').read_bytes())[str(fan)]
    which=defaultdict(list)
    for n,s in enumerate(names):
        t=profile(possible[1<<n]&varying)
        assert math.prod(map(len,t))==answer[s.decode()][5]
        which[t].append(s.decode())
    for p in var:
        which[tuple(tuple(bits(ds[q])) if p==q else (ds[q],) for q in var)].append(files[p])
    maximal=[]
    for t in sorted(which,key=lambda s:-math.prod(map(len,s))):
        if any(all(dominates(m,n) for m,n in zip(z,t)) for z in maximal):continue
        maximal.append(t)
    return [files[p] for p in var],which,maximal
if __name__=='__main__':
    data=load(Path(sys.argv[1]))
    for fan in [10000,1]:
        files,which,ms=scopes(data,fan)
        assert "run_cli" in which[ms[0]]
        assert all(any(all(dominates(x,y) for x,y in zip(m,t)) for m in ms) for t in which)
        print('arm',fan,len(which),len(ms))
        for t in ms[:20]:
            print(which[t][0],math.prod(map(len,t)),[len(x) for x in t],[(i,z) for i,z in enumerate(t) if not dominates(ms[0][i],z)])
        Path(sys.argv[2],str(fan)+'.json').write_text(json.dumps(ms))
