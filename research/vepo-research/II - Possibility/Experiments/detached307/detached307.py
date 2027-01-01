from whole305 import *
from roots306 import reachable,src,root
from source import scan,lines
def parent(D):
    P=set().union(*D)
    edges=defaultdict(list)
    for d in D:
        for p,b in d.items():
            for opts in targets(p,b):
                q,=[q for q in opts if q in P]
                edges[q].append(p)
    print("parents",len(edges),Counter(len(set(row))for row in edges.values()),"multi",Counter(len(row)for row in edges.values()))
    assert all(len(set(r))==1 for r in edges.values())
    result={q:r[0]for q,r in edges.items()}
    depth=Counter()
    for p in P:
        if not src(p):continue
        seen=set()
        while p in result:
            assert p not in seen
            seen.add(p);p=result[p]
        assert root(p)
        depth[len(seen)]+=1
    print("depth",depth)
    return result
class Probe:
    def __init__(self,pair,w):
        self.w=w;self.cache={};self.P=pair.paths
        self.eligible={k for k,s in pair.uses.items()if src(self.P[k[1]])and all(src(self.P[j])for t in s for j,r in pair.defs[k[0]][t])}
    def inspect(self,X):
        hit=reachable({p:b for p,b in X.items()if b})
        live=set();decl=defaultdict(list)
        for i,p in enumerate(self.P):
            b=X.get(p,b'')
            if (i,b)not in self.cache:
                self.w.charge("bytes",len(b))
                self.cache[i,b]=[(n,h,row)for row in lines(b)for n,h in scan(row)]
            self.w.charge("occurrences",len(self.cache[i,b]))
            for n,h,row in self.cache[i,b]:
                if h:decl[n].append(i)
                elif p in hit and (n,i,row)in self.eligible:live.add((n,i,row))
        failures={}
        for k in live:
            j,=decl[k[0]]
            if self.P[j]not in hit:failures[k]=j
        return len(live),failures
def check(D,pair,plan,tag,w):
    xs=[]
    replay(*D,plan,Work(),xs.append)
    f=Probe(pair,w)
    seen=set()
    P=pair.paths
    for t,X in enumerate(xs):
        n,bad=f.inspect(X)
        assert not bad or 0<t<len(xs)-1
        def same(i,j):return P[i].split('/')[1]==P[j].split('/')[1]
        print(tag,t,len(f.eligible),n,len(bad),sum(same(k[1],j)for k,j in bad.items()))
        for k,j in sorted(bad.items()):
            if (k,j)not in seen:
                if len(seen)<10:print("witness",k[0],P[k[1]],P[j],k[2][:100])
                seen.add((k,j))
    print(tag,"total",len(seen),len({k for k,j in seen}),w)
if __name__=='__main__':
    D=read(sys.argv[1])
    pair,_=graph(D,Work())
    parent(D)
    w=Work()
    check(D,pair,dict(refs=REFS,batches=pair.schedule(set()),fragments={}),"whole",w)
    check(D,pair,json.loads(Path('research/possibility/visits.json').read_bytes()),"parts",w)
