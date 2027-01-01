from parse293 import inputs
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import os,subprocess,trace_model,sys,re
from collections import Counter,defaultdict

def src(p):
    return bool(re.fullmatch('crates/[^/]+/src/.*[.]rs',p))
def root(p):
    return bool(re.fullmatch('crates/[^/]+/src/(?:main|lib)[.]rs',p))
def children(p,name):
    base=Path(p)
    folder=base.parent if root(p)or base.name=='mod.rs'else base.with_suffix('')
    return str(folder/(name+'.rs')),str(folder/name/'mod.rs')
def parse(D,parts):
    demo=b'mod one; pub mod two; mod three {} #[cfg(test)] mod other;'
    buffers=list(dict.fromkeys([demo]+[v for d in [*D,parts]for p,v in d.items()if src(p)and v]))
    tab={}
    with TemporaryDirectory(dir=os.environ.get('TMPDIR'))as tmp:
        with patch.object(trace_model,'HERE',Path(__file__).parent):cc=trace_model.build_reader(Path(tmp))
        for start in range(0,len(buffers),175):
            assert start<350
            batch=buffers[start:start+175]
            args=[]
            for i,v in enumerate(batch):
                q=Path(tmp)/str(i)
                q.write_bytes(v)
                args.append(q)
            out=subprocess.run([cc,*args],capture_output=True,text=True,check=True)
            flags=skip=0
            for line in out.stdout.splitlines():
                tag,*row=line.split()
                if tag=='P':
                    j,e=map(int,row)
                    flags+=e
                    buf=batch[j];tab[buf]=[]
                if tag=='M':
                    a,b,e=map(int,row)
                    if e or not re.fullmatch(rb'[A-Za-z_]\w*',buf[a:b]):skip+=1;continue
                    tab[buf].append(buf[a:b].decode())
            print("parser",len(batch),flags,skip,out.stderr.strip())
    assert tab[demo]==['one','two','other']
    return tab
def observe(X,T):
    G=defaultdict(list)
    bad=set()
    for p,buf in X.items():
        if not buf or not src(p):continue
        for n in T[buf]:
            choices=[q for q in children(p,n)if X.get(q)]
            if len(choices)==1:G[p].extend(choices)
            else:bad.add((p,n,len(choices)))
    seen={}
    stack=[p for p in sorted(X)if X[p]and root(p)]
    for p in stack:seen[p]=[p]
    while stack:
        p=stack.pop()
        for q in G[p]:
            if q not in seen:seen[q]=seen[p]+[q];stack.append(q)
    return bad,seen
def states(R,D,parts):
    X=dict(D[0]);used=set()
    yield X.copy()
    for row in R['batches']:
        for i in row:
            p=R['paths'][i]
            X[p]=parts[p]if p in parts and p not in used else D[1].get(p,b'')
            used.add(p)
        yield X.copy()

if __name__=='__main__':
    R,D,parts=inputs(sys.argv[1])
    T=parse(D,parts)
    a='crates/test/src/lib.rs';b,c=children(a,'foo')
    for n in range(3):
        X={a:b'a',**dict.fromkeys([b,c][:n],b'b')}
        for q in (a,a.replace('lib','unseen')):
            y=X.copy()
            y[q]=b'a'
            if q!=a:del y[a]
            z,H=observe(y,{b'a':['foo'],b'b':[]})
            assert (a in H)==(a==q)
            if q==a:assert bool(z)==(n!=1)
    distinct=set()
    for k,X in enumerate(states(R,D,parts)):
        bad,G=observe(X,T)
        direct={a for a in bad if a[0]in G}
        print('stage',k,len(G),len(bad),len(direct))
        for p,n,z in sorted(bad):
            if (p,n,z,p in G)not in distinct:
                print("issue",k,n,z,p,G.get(p))
                distinct.add((p,n,z,p in G))
