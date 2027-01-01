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
    P=sorted((t,p)for t in range(2) for p,v in D[t].items()if v and v!=D[1-t].get(p))
    failed=set()
    with TemporaryDirectory(dir=os.environ.get("TMPDIR"))as tmp:
        with patch.object(trace_model,'HERE',Path(__file__).parent):
            cc=trace_model.build_reader(Path(tmp))
        args=[]
        for i,p in enumerate(P):
            path=Path(tmp)/str(i)
            path.write_bytes(D[p[0]][p[1]])
            args.append(path)
        out=subprocess.run([cc,*args],text=True,capture_output=True,check=True)
    cuts={}
    known={'function_item','impl_item','struct_item','enum_item','trait_item','type_item','union_item','mod_item','use_declaration','const_item','static_item','foreign_mod_item','extern_crate_declaration'}
    flags=0
    for line in out.stdout.splitlines():
        tag,*row=line.split()
        if tag=='P':
            j,err=map(int,row)
            p=P[j];buf=D[p[0]][p[1]]
            flags+=err
            if err:failed.add(p[1])
            cuts[p]=[]
        elif tag=='I' and not err and row[2]in known:
            end=int(row[1])
            if buf[end:end+1]==b'\n':cuts[p].append(end+1)
    print("parser",len(P),flags,out.stderr.strip())
    return cuts,failed

from difflib import SequenceMatcher
from itertools import combinations

def compile_model(D,cuts,failed,separate,w):
    pair=Pair(D,w)
    path={}
    blocks=defaultdict(list)
    def new(i):
        v=len(path)+1
        assert v<=15000
        path[v]=i
        return v
    for i,p in enumerate(pair.paths):
        a,b=[d.get(p,b'')for d in D]
        if a==b:
            blocks[i].append((0,a));continue
        def split(t,buf):
            ends=sorted({z for z in cuts.get((t,p),[])if z<len(buf)and buf[z:].strip()}|{len(buf)})
            return [buf[s:z]for s,z in zip([0]+ends,ends)if z>s]
        if p in failed or any(v and not v.endswith(b'\n')for v in (a,b)):
            v=new(i)
            blocks[i].extend([(-v,a),(v,b)])
            continue
        L,R=split(0,a),split(1,b)
        w.charge("alignment",len(L)*len(R))
        for op,x,y,u,t in SequenceMatcher(None,L,R,autojunk=False).get_opcodes():
            if op=='equal':
                blocks[i].append((0,b''.join(L[x:y])))
            elif separate or not a:
                blocks[i].extend((-new(i),s)for s in L[x:y])
                blocks[i].extend((new(i),s)for s in R[u:t])
            else:
                v=new(i)
                blocks[i].extend([(-v,b''.join(L[x:y])),(v,b''.join(R[u:t]))])
        for sign,expected in [(-1,a),(1,b)]:
            assert b''.join(buf for g,buf in blocks[i]if g*sign>=0)==expected
        assert all(not buf or buf.endswith(b'\n') for g,buf in blocks[i])
    decl=defaultdict(list)
    uses=defaultdict(set)
    for i,row in blocks.items():
        for v,buf in row:
            w.charge("rescan",len(buf))
            for line in lines(buf):
                for n,h in scan(line):
                    if h:
                        if n in pair.defs:decl[n].append((v,i,line))
                    elif (n,i,line)in pair.uses:uses[n,i,line].add(v)
    assert set(pair.uses)==set(uses)
    clauses=set()
    def add(*C):
        c=set(C)
        if any(-v in c for v in c):return
        assert 2<=len(c)<=3 and min(c)<0<max(c)
        clauses.add(tuple(sorted(c)))
        w.charge('clauses',1,200000)
    for row in decl.values():
        for (x,*_),(y,*_)in combinations(row,2):
            assert x and y
            add(-x,-y)
    for k,guards in uses.items():
        n=k[0]
        allowed=[v for v,i,r in decl[n]if any((i,r)in pair.defs[n][t]for t in pair.uses[k])]
        assert allowed
        if 0 not in allowed:
            for v in guards:add(*allowed,*([-v]if v else[]))
    return path,blocks,sorted(clauses)

def schedule(path,clauses,w):
    fixed=[]
    choices=[]
    for C in clauses:
        arcs=[(-x,y)for x in C for y in C if x<0<y]
        if len(arcs)==1:fixed.extend(arcs)
        else:choices.append(arcs)
    best=1+len(path);sol=None
    first=None
    stack=[fixed]
    while stack:
        edges=stack.pop()
        w.charge("attempts",1,2000)
        w.charge("graph",len(path)+len(edges))
        G={i:[]for i in path}
        for a,b in edges:G[a].append(b)
        groups=scc(G)[::-1]
        peak=max([len({path[i]for i in C})for C in groups]or[0])
        if first is None:first=peak
        if peak>=best:continue
        time={i:j for j,C in enumerate(groups)for i in C}
        assert all(time[b]<=time[a]for a,b in edges)
        bad=next((row for row in choices if all(time[b]>time[a]for a,b in row)),None)
        if bad:
            for e in bad:stack.append(edges+[e])
        else:
            best,sol=peak,groups
            if first==best:break
    return first,best,sol

def verify(path,clauses,steps,w):
    inc=defaultdict(list)
    for c in clauses:
        for x in c:inc[abs(x)].append(c)
    done=set()
    for C in steps:
        assert not done.intersection(C)
        done.update(C)
        for i in C:
            w.charge("checks",len(inc[i]))
            for c in inc[i]:
                assert any((abs(x)in done)==(x>0)for x in c)
    assert done==set(path)
    return Counter(len({path[i]for i in C})for C in steps)

if __name__=='__main__':
    D=read(sys.argv[1])
    cuts,failed=bounds(D)
    print("failed",sorted(failed),flush=True)
    for separate in [False,True]:
        w=Work()
        path,blocks,clauses=compile_model(D,cuts,failed,separate,w)
        print("model",separate,len(path),Counter(map(len,clauses)),w,flush=True)
        try:
            base,peak,steps=schedule(path,clauses,w)
            print("schedule",base,peak,len(steps),verify(path,clauses,steps,w),w)
            print("proof",sha256(json.dumps(steps).encode()).hexdigest())
            for C in steps:
                if len(set(path[i]for i in C))>=max(peak,2):print('batch',len(C),sorted(set(path[i]for i in C)))
        except OverflowError as e:print("stop",e,w)
