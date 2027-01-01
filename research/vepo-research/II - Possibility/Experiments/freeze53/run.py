from guarded import *
from stage import ref,case,flags,bad,assemble
from real import triples,compile_family,direct
from synthesis import _group
from line_edits import _lines
from test_synthesis import legal
import math,hashlib,sys
d=Path(sys.argv[3])
rows=json.loads((d/'keys.json').read_text())
labels=json.loads((d/'labels.json').read_text())
for (n,p,x,h),y in zip(rows,labels,strict=True):
    assert flags.setdefault((p,x),(y,h))==(y,h)
    if y: print('new issue',p,'endpoint',x in [0,case['paths'][p][0]])
n,a,b,t=next(triples())
f=compile_family(a,b)
paths=_group(f,t)
check=direct(a,b)
terms=dict(case['terms'])
for arm in ('base','extend'):
    menus={}
    for p,(mask,xs) in case['paths'].items():
        if p in bad:
            menus[mask]={mask&ref}
        else:
            menus[mask]={x for (q,x),(v,h) in flags.items() if q==p and not v and
                       (arm=='extend' or x in (0,mask) or x in xs)}
        assert ref&mask in menus[mask]
    print(arm,Counter(map(len,menus.values())),sum(map(len,menus.values())),math.prod(map(len,menus.values())),flush=True)
    r,w,work,stats=compile_menu(len(f.gains),f.clauses,terms,menus)
    opt=min(r.poly)
    assert opt==12243
    print('work',w,work,stats)
    print('count',r.all,math.log2(r.all),flush=True)
    print('near',[(i,sum(c for j,c in r.poly.items() if j<=opt+i)) for i in range(33)],flush=True)
    budget=Budget()
    for i in sorted({opt,max(r.poly),max(x for x in r.poly if x<=opt+8)}):
        x=read(r,i,r.poly[i]-1)
        out=f.materialize(x)
        assert legal(x,f.clauses) and check(out)
        assert sum(distance(_lines(out.get(p,b'')),_lines(t.get(p,b'')),budget) for p in sorted(out.keys()|t.keys()))==i
        for p,(mask,xs) in case['paths'].items():
            assert x&mask in menus[mask]
            label,h=flags[p,x&mask]
            assert hashlib.sha256(out.get(p,b'')).hexdigest()==h
            if p in bad:
                assert label and out.get(p,b'')==assemble(paths[p],ref)
            else: assert not label
        print('sample',i,hex(x),flush=True)
    print('check',budget,flush=True)
