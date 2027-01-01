from pathlib import Path
import sys,json,hashlib
from real import triples,compile_family
from synthesis import _group
base=Path(__file__).resolve().parent.parent/'native50'
keys=json.loads((base/'keys.json').read_text())
labels=json.loads((base/'labels.json').read_text())
bad={(n,p,x):h for (n,p,x,h),v in zip(keys,labels) if v}
d=Path(sys.argv[3])
assert d.is_dir() and not list(d.iterdir())
rows=[]
size=0
for n,a,b,t in triples():
    for p,q in _group(compile_family(a,b),t).items():
        mask=sum(bit for bit,_ in q)
        xs=sorted(i for k,s,i in bad if k==n and s==p)
        if not xs or 0 in xs or mask in xs: continue
        for x in (0,mask,xs[0]):
            buf=b''.join(r for bit,words in q for r in words[bool(x&bit)])
            digest=hashlib.sha256(buf).hexdigest()
            if x==xs[0]: assert digest==bad[n,p,x]
            else: assert buf==(b if x else a).get(p,b'')
            size+=len(buf)
            assert len(rows)<50 and size<=16*1024**2
            (d/str(len(rows))).write_bytes(buf)
            rows.append((n,p,x,digest))
print('stage',len(rows),size,len({r[3] for r in rows}))
assert len(rows)==39
(d/'keys.json').write_text(json.dumps(rows))
