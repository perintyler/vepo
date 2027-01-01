from z import Z,postorder
from count import Solver,prepare,order,scope,bits
from synthesis import _group
from real import triples,compile_family,direct,lines
from collections import Counter
from pathlib import Path
import hashlib,json,sys

def stage(a,b,t,name):
    f=compile_family(a,b)
    members,rules,terms,seq=prepare(f,t)
    root=Solver().solve(members,rules,terms,seq)
    w=Counter()
    post=postorder(root)
    paths={}
    table={}
    for p,q in _group(f,t).items():
        mask=sum(b for b,_ in q)
        if not mask: continue
        z=Z(w)
        k=z.project(post,mask)
        (_,hist),tab=z.spectrum(k,{})
        local={}
        for j in range(hist[0][0]):
            x=z.read(k,tab,0,j)
            data=b''.join(r for b,words in q for r in words[bool(x&b)])
            assert x not in local and data.decode().encode()==data
            local[x]=True
            table[(name,p,x)]=data
        paths[p]=(mask,sorted(local))
    base=min(root.poly)
    meta=dict(members=list(members.items()),rules=rules,terms=list(terms.items()),base=base,number=root.poly[base],paths=paths)
    print('frame',name,base,root.poly[base],len(paths),len(table),sum(map(len,table.values())),w,flush=True)
    return meta,table

if __name__=='__main__':
    tmp=Path(sys.argv[3])
    assert tmp.is_dir() and '.vepo' not in tmp.parts and not list(tmp.iterdir())
    cases={}
    rows=[]
    size=0
    for name,a,b,t in triples():
        cases[name],table=stage(a,b,t,name)
        for key,buf in sorted(table.items()):
            j=len(rows)
            size+=len(buf)
            assert j<350 and size<=20*1024**2
            (tmp/str(j)).write_bytes(buf)
            rows.append([*key,hashlib.sha256(buf).hexdigest()])
    assert len(rows)==322
    (tmp/'keys.json').write_text(json.dumps(rows))
    (tmp/'model.json').write_text(json.dumps(cases))
    print('staged',len(rows),size,len({r[3] for r in rows}))
