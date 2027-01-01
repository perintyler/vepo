from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import json,os,subprocess
from struct import pack
from attached_ordinal import fingerprint
from line_edits import read_snapshot
from visit_route import REFS
from attachment_check import modules
from item_family import segments
from donor_response import labels
from rust_screen import endpoint
from order_blocks import Work

here=Path(__file__).parent
def corpus():
    path=here.parent/'compose584/main.log'
    assert sha256(path.read_bytes()).hexdigest()=='ea13779500f8e51c7fee7b9abc689756d74d1d2362313045015527e3d615aa68'
    K,n,_,V,C,_,H,R=json.loads(path.read_text().splitlines()[0][6:])
    code=int(next(row.split()[4] for row in (here.parent/'physical615/suite.log').read_text().splitlines() if row.startswith('ok mixed ')),16)
    x={j:bool(code>>j&1) for j in V}
    active=R+[labels(K,x)]
    old,new=map(read_snapshot,REFS)
    files=modules(old)|modules(new)
    w=Work()
    paths,_,streams=segments(old,new,w)
    S=dict(zip(paths,streams))
    parts=[S[p][i][1] for p,i,*_ in K]
    assert all(len(b)==K[i][4] for i,b in enumerate(parts))
    full=[]
    indexes=[]
    for k,mask in enumerate(active):
        M=defaultdict(list)
        for j,flag in enumerate(mask):
            if flag:M[K[j][0]].append(j)
        image={p:b''.join(parts[i] for i in js) for p,js in M.items()}
        if k<2:
            state=[old,new][k]
            assert image=={p:state[p] for p in modules(state).values()}
        else:
            expected=json.loads((here.parent/'mixed616/native.log').read_bytes())
            assert fingerprint(image)==expected['selected']['image']
        assert all(not b.startswith(b'\xef\xbb\xbf') and not b'\r' in b for b in image.values())
        full.extend(image.values())
        indexes.append(M)
    print('corpus',len(parts),sum(map(len,parts)),len(full),sum(map(len,full)),dict(w))
    return K,parts,full,indexes,active,files

def syn(B,buffers):
    data=b''.join(pack('<I',len(b))+b for b in buffers)+bytes(4)
    out=subprocess.check_output([B/'debug/parse617'],input=data)
    assert len(out)<40000000 and out.count(b'\n')<400000
    rows=[]
    errors={}
    for line in out.decode().splitlines():
        if line.startswith('file '):
            if line!='file 0':errors[len(rows)]=line
            rows.append([])
            continue
        kind,start,end,arity,name=line.split()
        start,end=int(start),int(end)
        assert 0<=start<end<=len(buffers[len(rows)-1])
        if kind=='D':assert buffers[len(rows)-1][start:end].decode()==name
        rows[-1].append((kind,start,end,int(arity),tuple(t.removeprefix('r#') for t in name.split('::'))))
    assert len(rows)==len(buffers)
    return rows,errors

def compare(parts,indexes,records):
    idx=len(parts)
    for k,M in enumerate(indexes):
        lost=Counter()
        added=Counter()
        for p,ids in M.items():
            delta=0
            target=Counter()
            for i in ids:
                for kind,l,h,n,name in records[i]:
                    target[kind,l+delta,h+delta,n,name]+=1
                delta+=len(parts[i])
            actual=Counter(records[idx])
            idx+=1
            lost.update(target-actual)
            added.update(actual-target)
        print('delta',k,sum(lost.values()),sum(added.values()),list(lost)[:2],list(added)[:2])
    assert idx==len(records)
if __name__=='__main__':
    data=corpus()
    K,parts,full,indexes,active,files=data
    rows,err=syn(Path(os.environ['BUILD']),parts+full)
    print('records',Counter(t[0] for row in rows[:len(parts)] for t in row),len(err),list(err.items())[:10])
    compare(parts,indexes,rows)
