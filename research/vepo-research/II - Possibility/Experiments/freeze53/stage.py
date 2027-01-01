from family import known,base
from count import *
from real import triples,compile_family
from synthesis import _group
from z import Z,postorder
from pathlib import Path
import sys,json,hashlib

ref=int(next(l for l in (base/'native50/result.txt').read_text().splitlines() if l.startswith('winner 021')).split()[2],16)
case=json.loads((base/'native50/model.json').read_text())['021']
flags={(p,x):info for (n,p,x),info in known().items() if n=='021'}
bad={p for p,(mask,xs) in case['paths'].items() if flags[p,ref&mask][0]}
assert len(bad)==17

def assemble(q,x):
    return b''.join(r for bit,w in q for r in w[bool(bit&x)])

def columns(mask,states):
    return len({tuple(bool(v&k) for k in states) for v in bits(mask)})

if __name__=='__main__':
    out=Path(sys.argv[3])
    assert out.is_dir() and not list(out.iterdir())
    name,a,b,t=next(triples())
    f=compile_family(a,b)
    paths=_group(f,t)
    members=dict(case['members'])
    terms=dict(case['terms'])
    rules=case['rules']
    seq,_=order(members,list(terms)+list(map(scope,rules)))
    root=Solver().solve(members,rules,terms,seq)
    post=postorder(root)
    work=Counter()
    rows=[]
    stats=Counter()
    def stage(p,x,kind):
        buf=assemble(paths[p],x)
        k=len(rows)
        if k>=350 or stats['bytes']+len(buf)>18*1024**2:
            return False
        (out/str(k)).write_bytes(buf)
        rows.append(['021',p,x,hashlib.sha256(buf).hexdigest()])
        stats['bytes']+=len(buf)
        stats[kind]+=1
        return True
    proposals=[]
    for p,(mask,xs) in case['paths'].items():
        if p in bad: continue
        if not rows:
            assert stage(p,ref&mask,'bridge')
            assert rows[-1][-1]==flags[p,ref&mask][1]
        allowed={x for x in xs if flags[p,x][0]==0}|{0,mask}
        assert columns(mask,allowed)<=10
        for x in (0,mask):
            if (p,x) not in flags:
                assert stage(p,x,'endpoint')
        if mask.bit_count()<=1: continue
        z=Z(work)
        top=z.project(post,mask)
        (_,counts),tables=z.spectrum(top,{},4)
        index=0
        for radius in range(1,5):
            if radius not in counts: continue
            size=counts[radius][0]
            stats['potential']+=size
            for j in range(min(40,size)):
                if index>=8: break
                x=z.read(top,tables,radius,j)
                stats['tested']+=1
                if x in allowed or (p,x) in flags:
                    stats['seen']+=1
                    continue
                if columns(mask,allowed|{x})>10:
                    stats['wide']+=1
                    continue
                allowed.add(x)
                proposals.append((index,radius,len(assemble(paths[p],x)),p,x))
                index+=1
    for i,r,n,p,x in sorted(proposals):
        if not stage(p,x,'extra'): stats['size_skip']+=1
    print(len(rows),stats,work)
    (out/'keys.json').write_text(json.dumps(rows))
