from fixed635 import *
from shape_reader import reader as shapes
from itertools import product
from pathlib import Path
def parse(binary,buffers):
    require(sum(map(len,buffers))<=40000000)
    require(all(0<len(b)<1<<21 and b'\r' not in b and not b.startswith(b'\xef\xbb\xbf') for b in buffers))
    data=b''.join(struct.pack('<I',len(b))+b for b in buffers)+bytes(4)
    out=subprocess.check_output([binary],input=data)
    require(len(out)<=80000000)
    codes=list(map(int,out.splitlines()))
    require(len(codes)==len(buffers))
    return codes
def valid(symbols):
    item=False
    for code in symbols:
        require(0<=code<=3)
        if code&1 and item:return False
        item |= bool(code&2)
    return True
def compile_local(binary,a,K,w):
    streams=dict(zip(a.atlas.paths,a.atlas.streams,strict=True))
    blobs=[streams[p][t][1] for p,t,*_ in K]
    codes=parse(binary,blobs)
    print("symbols",Counter(codes),sum(map(len,blobs)))
    require(min(codes)>=0)
    files=defaultdict(list)
    for j,(p,t,r,g,*_) in enumerate(K):files[p].append(j)
    rules=set()
    reasons=set()
    for p,J in files.items():
        for ix,k in enumerate(J):
            if not codes[k]&1:continue
            for j in J[:ix]:
                w.charge('pairs',1)
                if not codes[j]&2:continue
                r,g=K[j][2:4]
                q,h=K[k][2:4]
                require(r==q)
                c={-r,-g,-h}-{-TRUE}
                if TRUE in c or any(-z in c for z in c):continue
                require(c)
                row=tuple(sorted(c))
                rules.add(row)
                reasons.add((p,j,k))
                w.charge('rows',1,100000)
        for ix,k in enumerate(J):
            if not blobs[k].endswith(b'\n'):
                for j in J[ix+1:]:require(K[j][3]==-K[k][3])
    print("forbid",sorted(rules),sorted(reasons)[:12])
    for p in sorted(set(z[0] for z in reasons)):
        J=files[p]
        vars=sorted({abs(K[j][3]) for j in J}-{TRUE})
        if len(vars)>12:
            print("limit",p,len(vars))
            continue
        variants=[]
        predicted=[]
        total=0
        for mask in product([False,True],repeat=len(vars)):
            x=dict(zip(vars,mask))|{TRUE:True}
            keep=[j for j in J if x[abs(K[j][3])]==(K[j][3]>0)]
            buf=b''.join(blobs[j] for j in keep)
            if not buf:continue
            if total+len(buf)>40000000:break
            total+=len(buf)
            variants.append(buf)
            predicted.append(valid([codes[j] for j in keep]))
        else:
            actual=[z>=0 for z in parse(binary,variants)]
            print("local",p,len(vars),len(variants),total,Counter(zip(predicted,actual)))
            require(predicted==actual)
            continue
        print("limit bytes",p,len(vars))
    return sorted(rules)
def controls(binary):
    seq=[b"fn f() {}\n",b"//! sample\n",b"#![allow(unused)]\n",b"// line\n",b"mod x { //! local\n }\n"]
    C=parse(binary,seq)
    assert C==[2,1,1,0,2]
    tests=[d for z in range(1,5) for d in product(range(len(seq)),repeat=z)]
    actual=parse(binary,[b''.join(seq[j] for j in d) for d in tests])
    assert [x>=0 for x in actual]==[valid(C[j] for j in d) for d in tests]
    assert parse(binary,[b"#!/bin/rust\nfn main(){}\n"])==[-2]
    print("controls",len(tests),Counter(actual))
def analyze(binary,r,s,old,new):
    a=SimpleNamespace(atlas=Raw(old,new,Work()))
    existential(a,old,new,Work())
    K=[(*z,0) for z in terms(a)]
    w=Work()
    guards=compile_local(binary,a,K,w)
    print("guard",r,s,guards,dict(w))
if __name__=="__main__":
    with shapes() as binary:
        controls(binary)
        for r,s,old,new in cases():
            print("test",r,s)
            analyze(binary,r,s,old,new)
