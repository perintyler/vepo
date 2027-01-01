import trace_model
from syntax267 import *
import re
from unittest.mock import patch

def reader(buffers):
    ans={}
    with TemporaryDirectory(dir=os.environ.get('TMPDIR'))as tmp:
        with patch.object(trace_model,'HERE',Path(__file__).parent):
            cc=build_reader(Path(tmp))
        for offset in range(0,len(buffers),220):
            batch=buffers[offset:offset+220]
            argv=[]
            for n,v in enumerate(batch):
                path=Path(tmp)/str(n)
                path.write_bytes(v)
                argv.append(path)
            run=subprocess.run([cc,*argv],capture_output=True,text=True,check=True)
            flags=0
            for line in run.stdout.splitlines():
                kind,*row=line.split()
                if kind=='P':
                    j,e=map(int,row)
                    flags+=e
                    buf=batch[j]
                    ans[buf]=head,body={},{}
                elif kind=='F':
                    start,end,a,b,impl,n,self=map(int,row)
                    public=bool(re.match(rb'pub\s',buf[start:a]))
                    head[a,b]=(n,self,public)
                elif kind=='C':
                    start,a,b,t,n=map(int,row)
                    body[a,b]=(t,n)
            print('parser',len(batch),flags,run.stderr.strip())
    return ans

def audit(raw,paths,tables,w):
    D,decls,uses=raw
    defs=defaultdict(list)
    calls=defaultdict(list)
    for i,row in enumerate(D):
        aliases=defaultdict(int)
        for j,buf in enumerate(row):aliases[buf]|=1<<j
        for buf,mask in aliases.items():
            if not buf:continue
            heads,body=tables[buf]
            offset=0
            for line in lines(buf):
                decls0={m.start(1)for m in decl.finditer(line)}
                for m in call.finditer(line):
                    w.charge('tokens',1)
                    pos=offset+m.start(1),offset+m.end(1)
                    if m.start(1)in decls0:
                        if pos in heads:defs[m[1]].append((mask,i,*heads[pos]))
                    elif pos in body:calls[m[1],i,line].append((mask,*body[pos]))
                offset+=len(line)
    level={}
    for k,entries in calls.items():
        name,i,line=k
        best=0
        for mask,t,n in entries:
            if t<2:
                best=4
                break
            for subset,j,q,self,public in defs[name]:
                w.charge('matches',1)
                if not mask&subset or not self:continue
                x=1
                if q==n and q>=0:
                    x=2+int(public or paths[i].split('/')[1]==paths[j].split('/')[1])
                best=max(best,x)
        level[k]=best
    return level

def analyze(raw,level,cut,w):
    D,decls,uses=raw
    F=(1<<len(D[0]))-1
    kept={k:m for k,m in uses.items()if level.get(k,-1)>=cut}
    S,A,u,t=derive((D,decls,kept),F,F,w)
    g=Graph(S,A,True,None,w)
    n=score(g,S,w)
    X=[tuple(v.index(v[j])for v in D)for j in range(len(D[0]))]
    hist=Counter()
    for x,y in combinations(X,2):
        steps=route(x,y,A)
        hist[size(steps)]+=1
        for z in one(x,y,steps):
            w.charge('checks',sum(map(len,A)))
            assert all(T[z[i]]>>z[j]&1 for i,row in enumerate(A)for j,T in row.items())
    pieces=list(partition(S,A,w))
    cores=[prod(m.bit_count()for m in fold(Q,A,w)[0])for Q in pieces]
    forced=[i for i in range(len(D))if not pieces[0][i]&pieces[1][i]]if len(pieces)==2 else []
    print('cut',cut,len(kept),len(t),n,w['edges'],cores,forced,dict(sorted(hist.items())),[p for p in route(X[0],X[-1],A)if len(p)>1],flush=True)
    return n

if __name__=='__main__':
    root=Path(__file__).parent.parent
    hist=(root/'midpoint174'/'history.txt').read_text().splitlines()
    data={};groups=[]
    for runname,folder in zip(['transfer139','midpoint174','history118'],sys.argv[1:],strict=True):
        ix=json.loads((root/runname/'sources.json').read_bytes())
        groups.append(set(ix))
        for ref in ix:data[ref]=fetch(ix,folder,ref)
    demo=b'impl X { pub fn f(&self,x:u8){self.f(1);self.f();} fn g(x:u8){} }'
    buffers=list(dict.fromkeys([demo]+[v for r in sorted(data)for v in data[r].values()if v]))
    tables=reader(buffers)
    heads,calls=tables[demo]
    assert list(heads.values())==[(1,1,True),(1,0,False)]and list(calls.values())==[(2,1),(2,0)]
    for label,G in zip('ABCD',[*groups[:2],groups[0]|groups[1],groups[2]]):
        refs=sorted(G,key=hist.index,reverse=True)
        w=Work()
        donors=[data[r]for r in refs]
        raw=scan_once(donors,w)
        paths=sorted(set().union(*donors))
        level=audit(raw,paths,tables,w)
        print(label,w)
        for name in [b'insert',b'map_err',b'symlink_target',b'env',b'next',b'range']:
            print(name,Counter(c for k,c in level.items()if k[0]==name))
        prev=0
        for cut in range(5):
            n=analyze(raw,level,cut,Work())
            assert n>=prev
            prev=n
