from pathlib import Path
import sys
base=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(base/'suite80'),str(base/'cohorts82'),str(base/'reach79')]
from scope import *
from relation import reverse,partition
def allparts(data,fan):
    files,ds,obs,defs=data
    names,rows=extract(data,fan)
    w=Counter()
    var=[i for i,x in enumerate(ds) if x>1]
    top=tuple(tuple(bits(ds[i])) for i in var)
    bottom=tuple((ds[i],) for i in var)
    low,high=reverse(rows,w)
    relevant={}
    for n,parts in rows.items():
        z=defaultdict(list)
        for p,v in parts.items():
            bins=defaultdict(int)
            for j,(b,e) in enumerate(v):bins[b]|=1<<j
            if len(bins)>1:z[p]=tuple(bins.values())
        if z:relevant[n]=z
    def profiles(reach):
        tags=[defaultdict(list) for _ in names]
        for n,z in relevant.items():
            for b in bits(reach[n]):
                m=tags[b.bit_length()-1]
                for p,v in z.items():m[p].extend(v)
        return Counter(tuple(split(ds[i],m[i]) for i in var) for m in tags)
    lo,hi=profiles(low),profiles(high)
    k=len(names)//10
    groups,a,b,_=partition(rows,ds,k,Counter())
    P=tuple(tuple(sorted(sum(1<<i for i in part) for part in file)) for file in groups)
    return lo,hi,top,bottom,P
def finer(x,y):return all(dominates(a,b) for a,b in zip(x,y))
def size(x):return math.prod(map(len,x))
if __name__=='__main__':
    data=load(Path(sys.argv[1]))
    for fan in [1,10000]:
        lo,hi,top,bottom,P=allparts(data,fan)
        print(fan,len(lo),len(hi),'cohort',size(P),sum(m for t,m in lo.items() if finer(t,P)),sum(m for t,m in hi.items() if not finer(P,t)))
        print('rank',sorted([(m,size(t)) for t,m in lo.items()],reverse=True)[:12])
        print('large',sorted([(size(t),m) for t,m in hi.items()],reverse=True)[:10])
        Path(sys.argv[2],str(fan)+'.json').write_text(json.dumps([list(lo.items()),list(hi.items()),top,bottom,P]))
