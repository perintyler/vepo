from frontier265 import *
from trace_model import build_reader
from source import decl,call
from tempfile import TemporaryDirectory
import subprocess,os

def parse(buffers):
    tables={}
    with TemporaryDirectory(dir=os.environ.get('TMPDIR'))as tmp:
        parser=build_reader(Path(tmp))
        for offset in range(0,len(buffers),220):
            batch=buffers[offset:offset+220]
            args=[]
            for i,buf in enumerate(batch):
                path=Path(tmp)/str(i)
                path.write_bytes(buf)
                args.append(path)
            p=subprocess.run([parser,*args],capture_output=True,check=True,text=True)
            flags=0
            for line in p.stdout.splitlines():
                tag,*args=line.split()
                if tag=='P':
                    j,e=map(int,args)
                    flags+=e
                    tables[batch[j]]={}
                elif tag=='C':
                    owner,start,end,kind=map(int,args)
                    tables[batch[j]][start,end]=kind
            print('parse',len(batch),flags,p.stderr.strip(),flush=True)
    assert len(tables)==len(buffers)
    return tables
def annotate(raw,tables,w):
    D,decls,uses=raw
    tag=defaultdict(set)
    for i,row in enumerate(D):
        for v in dict.fromkeys(row):
            if not v:continue
            start=0
            for line in lines(v):
                heads={m.start(1)for m in decl.finditer(line)}
                for m in call.finditer(line):
                    w.charge('matches',1)
                    if m.start(1)in heads:continue
                    key=m[1],i,line
                    q=tables[v].get((start+m.start(1),start+m.end(1)))
                    if q is not None:tag[key].add(q)
                start+=len(line)
            assert start==len(v)
    return tag

def measure(raw,flag,mode,prev,w):
    D,decls,uses=raw
    F=(1<<len(D[0]))-1
    kept=uses if mode==3 else {k:m for k,m in uses.items()if any(q<=mode for q in flag.get(k,()))}
    S,A,u,t=derive((D,decls,kept),F,F,w)
    g=Graph(S,A,True,None,w)
    n=score(g,S,w)
    assert n>=prev
    X=[tuple(row.index(row[j])for row in D)for j in range(len(D[0]))]
    direct=Counter()
    for x,y in combinations(X,2):
        schedule=route(x,y,A)
        direct[size(schedule)]+=1
        for v in one(x,y,schedule):
            w.charge('checks',sum(map(len,A)))
            assert all(T[v[i]]>>v[j]&1 for i,G in enumerate(A)for j,T in G.items())
    parts=[]
    for Q in partition(S,A,w):
        if len(parts)>=128:raise OverflowError('pieces')
        z=score(g,Q,w)
        if z:
            core,steps=fold(Q,A,w)
            parts.append((Q,z,prod(m.bit_count()for m in core)))
    assert sum(p[1]for p in parts)==n
    low=None
    if len(parts)==2:
        L,R=[row[0]for row in parts]
        low=[i for i in range(len(D))if not L[i]&R[i]]
    print(mode,len(kept),len(t),sum(map(len,A))//2,n,w['states'],w['edges'],len(parts),[p[2]for p in parts],low,dict(sorted(direct.items())),flush=True)
    return n
if __name__=='__main__':
    root=Path(__file__).parent.parent
    hist=(root/'midpoint174'/'history.txt').read_text().splitlines()
    data={};groups=[]
    for runname,folder in zip(['transfer139','midpoint174','history118'],sys.argv[1:],strict=True):
        ix=json.loads((root/runname/'sources.json').read_bytes())
        groups.append(set(ix))
        for ref in ix:data[ref]=fetch(ix,folder,ref)
    demo=b'fn test() { a(); x::a(); y.a(); /* a(); */ }'
    buffers=list(dict.fromkeys([demo]+[v for r in sorted(data)for v in data[r].values()if v]))
    tables=parse(buffers)
    assert list(tables[demo].values())==[0,1,2]
    for label,G in zip('ABCD',[*groups[:2],groups[0]|groups[1],groups[2]]):
        refs=sorted(G,key=hist.index,reverse=True)
        w=Work()
        raw=scan_once([data[r]for r in refs],w)
        flag=annotate(raw,tables,w)
        print(label,len(G),w,flush=True)
        prev=0
        for mode in [3,2,1,0,-1]:
            u=Work()
            try:prev=measure(raw,flag,mode,prev,u)
            except OverflowError as e:print('cap',mode,str(e),u)
