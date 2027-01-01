from witness284 import Pair,fetch,lines,scan,Work
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import trace_model,sys,json,subprocess,os
from collections import defaultdict,Counter
from itertools import product,permutations
from kernel272 import scc
from hashlib import sha256
def read(folder):
    ix=json.loads((Path(__file__).parent.parent/'obligations11'/'sources.json').read_bytes())
    ids=['6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b','d6036f206787580a4b0f6d8548b43e1579589ecf']
    return [fetch(ix,folder,r)for r in ids]
def bounds(D):
    P=sorted(p for p,v in D[1].items()if v and not D[0].get(p))
    with TemporaryDirectory(dir=os.environ.get("TMPDIR"))as tmp:
        with patch.object(trace_model,'HERE',Path(__file__).parent):
            cc=trace_model.build_reader(Path(tmp))
        args=[]
        for i,p in enumerate(P):
            path=Path(tmp)/str(i)
            path.write_bytes(D[1][p])
            args.append(path)
        out=subprocess.run([cc,*args],text=True,capture_output=True,check=True)
    cuts={}
    known={'function_item','impl_item','struct_item','enum_item','trait_item','type_item','union_item','mod_item','use_declaration','const_item','static_item','foreign_mod_item','extern_crate_declaration'}
    flags=0
    for line in out.stdout.splitlines():
        tag,*row=line.split()
        if tag=='P':
            j,err=map(int,row)
            p=P[j];buf=D[1][p]
            flags+=err
            cuts[p]=[]
        elif tag=='I' and not err and row[2]in known:
            end=int(row[1])
            if buf[end:end+1]==b'\n':cuts[p].append(end+1)
    print("parser",len(P),flags,out.stderr.strip())
    return cuts

class Model:
    def __init__(self,D,cuts,w):
        self.w=w
        self.D=D
        self.pair=pair=Pair(D,w)
        self.path=path=[]
        self.chunks=chunks=defaultdict(list)
        self.decl=decl=defaultdict(list)
        self.use=use=defaultdict(set)
        for i,p in enumerate(pair.paths):
            old,new=[d.get(p,b'')for d in D]
            ranges=[]
            if old==new:ranges=[(None,1,old)]
            else:
                ends=sorted({z for z in cuts.get(p,[])if z<len(new)and new[z:].strip()}|{len(new)})
                assert not old or len(ends)==1
                start=0
                for end in ends:
                    assert end==len(new)or new[end-1]==10
                    v=len(path)
                    path.append(i)
                    buf=new[start:end]
                    chunks[i].append((v,buf))
                    ranges.append((v,1,buf))
                    if old:ranges.append((v,0,old))
                    start=end
            for v,h,buf in ranges:
                w.charge('rescan',len(buf))
                for ln in lines(buf):
                    for name,head in scan(ln):
                        if head:
                            if name in pair.defs:decl[name].append((i,ln,v,h))
                        elif (name,i,ln)in pair.uses:use[name,i,ln].add((v,h))
        assert len(path)<=4096 and set(use)==set(pair.uses)
        self.G=G={v:set()for v in range(len(path))}
        self.incidence=defaultdict(list)
        def derive(k,scope):
            scope.discard(None)
            assert len(scope)<=3
            states=[dict(zip(scope,s))for s in product(range(2),repeat=len(scope))]
            valid=[x for x in states if self.check(k,x)]
            w.charge('truth',len(states))
            for i in scope:self.incidence[i].append(k)
            if len(valid)<len(states):
                arcs=[(a,b)for a,b in permutations(scope,2)if all(x[a]<=x[b]for x in valid)]
                assert all((x in valid)==all(x[a]<=x[b]for a,b in arcs)for x in states)
                for a,b in arcs:
                    w.charge("arcs",1,500000)
                    G[a].add(b)
        for n,row in decl.items():
            derive(n,{v for i,r,v,h in row})
        for k,occ in use.items():
            inds={v for v,h in occ}
            if len(occ)>1 and len(inds)>1:
                # When a new-only key is repeated, all copies require the same provider.
                for v,h in sorted(occ):
                    assert pair.uses[k]=={1}and h==1
                    derive((k,v),{v}|{a for i,r,a,b in decl[k[0]]})
            else:derive(k,inds|{a for i,r,a,b in decl[k[0]]})

    def check(self,k,x):
        if isinstance(k,bytes):
            return sum(v is None or x[v]==h for i,r,v,h in self.decl[k])<=1
        if len(k)==2:
            k,v=k
            if not x[v]:return True
        elif not any(v is None or x[v]==h for v,h in self.use[k]):return True
        return any((v is None or x[v]==h)and any((i,r)in self.pair.defs[k[0]][t]for t in self.pair.uses[k])for i,r,v,h in self.decl[k[0]])

    def run(self):
        P=scc(self.G)
        idx={i:k for k,C in enumerate(P)for i in C}
        pred={k:{idx[j]for i in C for j in self.G[i]}-{k}for k,C in enumerate(P)}
        X=dict.fromkeys(self.G,0)
        def full():
            assert all(self.check(k,X)for k in [*self.decl,*self.use])
        full()
        done=set()
        steps=[]
        while len(done)<len(P):
            self.w.charge("ready",len(P))
            k=next(i for i in range(len(P))if i not in done and pred[i]<=done)
            done.add(k)
            C=P[k]
            for i in C:X[i]=1
            for i in C:
                self.w.charge("checks",len(self.incidence[i]))
                assert all(self.check(key,X)for key in self.incidence[i])
            paths=sorted({self.path[i]for i in C})
            steps.append((paths,C))
            for i in paths:
                seq=self.chunks[i]
                self.w.charge("fragments",len(seq))
                active=[buf for v,buf in seq if X[v]]
                assert all(buf.endswith(b'\n')for buf in active[:-1])
                if len(active)==len(seq):assert b''.join(active)==self.D[1].get(self.pair.paths[i],b'')
        full()
        print("schedule",len(X),sum(map(len,self.G.values())),len(steps),Counter(len(paths)for paths,C in steps),sum(len(paths)for paths,C in steps),self.w)
        for paths,C in steps:
            if len(paths)>1:print("batch",len(paths),paths)
        return steps
if __name__=='__main__':
    D=read(sys.argv[1])
    cuts=bounds(D)
    print('split',len(cuts),sum(map(len,cuts.values())))
    for model in [{},cuts]:
        M=Model(D,model,Work())
        steps=M.run()
        print("proof",sha256(json.dumps(steps).encode()).hexdigest())
