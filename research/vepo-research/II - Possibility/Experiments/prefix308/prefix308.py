from detached307 import *
def crate(p):return p.split('/')[1].replace('-','_')
def names(D):
    par={}
    P=set().union(*D)
    for d in D:
        for p,b in d.items():
            if not src(p):continue
            for m,opts in zip(MODULE.finditer(b),targets(p,b),strict=True):
                q,=[q for q in opts if q in P]
                edge=p,m[1].decode()
                assert par.setdefault(q,edge)==edge
    def path(q):
        if root(q):return (crate(q),)
        p,n=par[q]
        return path(p)+(n,)
    tab={path(q):q for q in par}
    assert len(tab)==len(par)
    return par,tab
def chain(p,ln,tab):
    for m in re.finditer(rb'(?<![\w:])(crate|vepo_\w+)::((?:[A-Za-z_]\w*::)+)',ln):
        top=m[1].decode()
        key=(crate(p)if top=='crate'else top,)
        target=None
        for part in m[2].decode().split('::')[:-1]:
            key+=(part,)
            if key not in tab:break
            target=tab[key]
        if target:
            yield target,top=='crate',bool(re.match(rb'^\s*(?:pub(?:\([^)]*\))?\s+)?use\s+',ln))
class Index308:
    def __init__(self,D,w):
        self.w=w
        self.cache={}
        self.par,self.tab=names(D)
        refs=defaultdict(set)
        for t,d in enumerate(D):
            for p,b in d.items():
                for k in self.keys(p,b):refs[k].add(t)
        attached=[reachable({p:b for p,b in d.items()if b})for d in D]
        self.keep={k for k,row in refs.items()if all(k[2]in attached[t]for t in row)}
        print("scope",len(refs),len(self.keep),Counter((k[3],k[4])for k in sorted(self.keep)))
    def keys(self,p,b):
        if (p,b)not in self.cache:
            self.w.charge("bytes",len(b))
            self.cache[p,b]={(p,ln,*k)for ln in lines(b)for k in chain(p,ln,self.tab)}if src(p)else set()
        return self.cache[p,b]
    def observe(self,X):
        att=reachable({p:b for p,b in X.items()if b})
        live=set()
        for p in att:
            keys=self.keys(p,X[p])
            self.w.charge("keys",len(keys))
            live.update(keys)
        assert live<=self.keep
        return {k for k in live if k[2]not in att}
def evaluate(f,D,plan,label):
    out=set()
    X=[]
    replay(*D,plan,Work(),X.append)
    hist=[]
    for j,Z in enumerate(X):
        bad=f.observe(Z)
        hist.append(len(bad));out.update(bad)
    assert hist[0]==hist[-1]==0
    print(label,hist,len(out),Counter((k[3],k[4])for k in sorted(out)))
    for p,line,q,local,imp in sorted(out)[:36]:print("case",p,q,local,imp,line.strip()[:160])
if __name__=='__main__':
    D=read(sys.argv[1])
    pair,_=graph(D,Work())
    f=Index308(D,Work())
    evaluate(f,D,dict(refs=REFS,batches=pair.schedule(set()),fragments={}),"whole")
    evaluate(f,D,json.loads(Path('research/possibility/visits.json').read_bytes()),"parts")
    print(f.w)
